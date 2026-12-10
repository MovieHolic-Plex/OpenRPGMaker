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


def hex_to_rgba(hex_str: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def hspan(draw: ImageDraw.ImageDraw, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    draw.line([(x0, y), (x1, y)], fill=color)


def put_pixels(img: Image.Image, coords: list[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
    for x, y in coords:
        img.putpixel((x, y), color)


def draw_umbrella_thorn_sapling() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Ramp shortcuts
    F = [hex_to_rgba(c) for c in PALETTE["foliage"]]
    W = [hex_to_rgba(c) for c in PALETTE["wood"]]
    WHT = [hex_to_rgba(c) for c in PALETTE["white"]]
    SH_OUTER = hex_to_rgba(PALETTE["asphalt"][1])
    SH_CORE = hex_to_rgba(PALETTE["ink"][0])

    # 1. Opaque soft contact shadow at trunk base (y = 27..30)
    hspan(draw, 27, 11, 20, SH_OUTER)
    hspan(draw, 28, 9, 22, SH_OUTER)
    hspan(draw, 28, 11, 20, SH_CORE)
    hspan(draw, 29, 9, 22, SH_OUTER)
    hspan(draw, 29, 11, 20, SH_CORE)
    hspan(draw, 30, 11, 20, SH_OUTER)
    hspan(draw, 30, 13, 18, SH_CORE)

    # 2. Wide, flat-topped 3/4 green umbrella canopy (x = 1..30, y = 2..13)
    # Outer silhouette filled with darkest foliage ramp shade F[0]
    hspan(draw, 2, 9, 21, F[0])
    hspan(draw, 3, 5, 25, F[0])
    hspan(draw, 4, 3, 27, F[0])
    hspan(draw, 5, 2, 29, F[0])
    for y in range(6, 11):
        hspan(draw, y, 1, 30, F[0])
    hspan(draw, 11, 2, 29, F[0])
    # Three scalloped underside lobes across front-bottom edge
    hspan(draw, 12, 3, 8, F[0])
    hspan(draw, 12, 10, 21, F[0])
    hspan(draw, 12, 23, 28, F[0])
    hspan(draw, 13, 4, 7, F[0])
    hspan(draw, 13, 11, 20, F[0])
    hspan(draw, 13, 24, 27, F[0])

    # Canopy top plane (y = 3..9) & shaded front face/underside (y = 10..12)
    # Row 3 (flat crown apex)
    hspan(draw, 3, 9, 12, F[6])
    hspan(draw, 3, 13, 17, F[5])
    hspan(draw, 3, 18, 21, F[4])

    # Row 4
    hspan(draw, 4, 5, 7, F[5])
    hspan(draw, 4, 8, 12, F[6])
    hspan(draw, 4, 13, 16, F[5])
    img.putpixel((17, 4), F[3])
    hspan(draw, 4, 18, 21, F[5])
    hspan(draw, 4, 22, 25, F[4])

    # Row 5
    hspan(draw, 5, 3, 5, F[5])
    hspan(draw, 5, 6, 9, F[6])
    hspan(draw, 5, 10, 13, F[5])
    hspan(draw, 5, 14, 15, F[4])
    hspan(draw, 5, 16, 17, F[3])
    hspan(draw, 5, 18, 21, F[5])
    hspan(draw, 5, 22, 24, F[4])
    hspan(draw, 5, 25, 27, F[3])

    # Row 6
    img.putpixel((2, 6), F[4])
    hspan(draw, 6, 3, 5, F[6])
    hspan(draw, 6, 6, 8, F[5])
    img.putpixel((9, 6), F[3])
    hspan(draw, 6, 10, 14, F[5])
    hspan(draw, 6, 15, 17, F[4])
    img.putpixel((18, 6), F[3])
    hspan(draw, 6, 19, 23, F[4])
    hspan(draw, 6, 24, 27, F[3])
    hspan(draw, 6, 28, 29, F[2])

    # Row 7 (front-center foliage pad catches top-left light)
    hspan(draw, 7, 2, 4, F[5])
    hspan(draw, 7, 5, 8, F[4])
    img.putpixel((9, 7), F[3])
    hspan(draw, 7, 10, 13, F[6])
    hspan(draw, 7, 14, 16, F[5])
    hspan(draw, 7, 17, 18, F[4])
    img.putpixel((19, 7), F[3])
    hspan(draw, 7, 20, 23, F[4])
    hspan(draw, 7, 24, 26, F[3])
    hspan(draw, 7, 27, 29, F[2])

    # Row 8
    hspan(draw, 8, 2, 6, F[4])
    hspan(draw, 8, 7, 8, F[3])
    img.putpixel((9, 8), F[2])
    hspan(draw, 8, 10, 14, F[5])
    hspan(draw, 8, 15, 17, F[4])
    hspan(draw, 8, 18, 19, F[3])
    hspan(draw, 8, 20, 22, F[4])
    hspan(draw, 8, 23, 25, F[3])
    hspan(draw, 8, 26, 28, F[2])
    img.putpixel((29, 8), F[1])

    # Row 9 (transition from top plane into front face)
    hspan(draw, 9, 2, 6, F[3])
    hspan(draw, 9, 7, 9, F[2])
    hspan(draw, 9, 10, 14, F[4])
    hspan(draw, 9, 15, 18, F[3])
    hspan(draw, 9, 19, 20, F[2])
    hspan(draw, 9, 21, 23, F[3])
    hspan(draw, 9, 24, 26, F[2])
    hspan(draw, 9, 27, 29, F[1])

    # Row 10 (front face skirt)
    hspan(draw, 10, 2, 6, F[2])
    hspan(draw, 10, 7, 9, F[1])
    hspan(draw, 10, 10, 13, F[3])
    hspan(draw, 10, 14, 18, F[2])
    hspan(draw, 10, 19, 21, F[1])
    hspan(draw, 10, 22, 24, F[2])
    hspan(draw, 10, 25, 29, F[1])

    # Row 11 (scalloped overhang & lobe notches at x=9 and x=22)
    hspan(draw, 11, 3, 4, F[2])
    hspan(draw, 11, 5, 8, F[1])
    img.putpixel((9, 11), F[0])
    hspan(draw, 11, 10, 13, F[2])
    hspan(draw, 11, 14, 21, F[1])
    img.putpixel((22, 11), F[0])
    hspan(draw, 11, 23, 24, F[2])
    hspan(draw, 11, 25, 28, F[1])

    # Row 12 (recessed dark underside pockets)
    hspan(draw, 12, 4, 7, F[1])
    hspan(draw, 12, 11, 20, F[1])
    hspan(draw, 12, 24, 27, F[1])

    # 3. Thin dark trunk splitting into 4 umbrella branches (y = 14..29)
    # Row 14: 4 separated branches meeting the canopy lobes
    for x0, shade in [(5, W[2]), (11, W[1]), (18, W[1]), (24, W[1])]:
        hspan(draw, 14, x0, x0 + 2, W[0])
        img.putpixel((x0 + 1, 14), shade)

    # Row 15
    for x0, shade in [(6, W[3]), (11, W[3]), (18, W[2]), (23, W[2])]:
        hspan(draw, 15, x0, x0 + 2, W[0])
        img.putpixel((x0 + 1, 15), shade)

    # Row 16 (outer zigzag elbows)
    for x0, shade in [(7, W[4]), (11, W[3]), (18, W[2]), (22, W[2])]:
        hspan(draw, 16, x0, x0 + 2, W[0])
        img.putpixel((x0 + 1, 16), shade)

    # Row 17 (secondary branches merge into left & right primary limbs)
    hspan(draw, 17, 8, 13, W[0])
    img.putpixel((9, 17), W[4])
    img.putpixel((11, 17), W[3])
    img.putpixel((12, 17), W[2])

    hspan(draw, 17, 18, 23, W[0])
    img.putpixel((19, 17), W[3])
    img.putpixel((20, 17), W[2])
    img.putpixel((22, 17), W[2])

    # Row 18
    hspan(draw, 18, 9, 14, W[0])
    img.putpixel((10, 18), W[4])
    img.putpixel((11, 18), W[3])
    img.putpixel((12, 18), W[2])
    img.putpixel((13, 18), W[1])

    hspan(draw, 18, 17, 22, W[0])
    img.putpixel((18, 18), W[3])
    img.putpixel((19, 18), W[2])
    img.putpixel((20, 18), W[2])
    img.putpixel((21, 18), W[1])

    # Row 19 (main Y-fork convergence)
    hspan(draw, 19, 10, 21, W[0])
    img.putpixel((12, 19), W[4])
    img.putpixel((13, 19), W[3])
    img.putpixel((14, 19), W[2])
    img.putpixel((17, 19), W[2])
    img.putpixel((18, 19), W[2])
    img.putpixel((19, 19), W[1])

    # Row 20 (fork collar)
    hspan(draw, 20, 12, 19, W[0])
    img.putpixel((14, 20), W[4])
    img.putpixel((15, 20), W[3])
    img.putpixel((16, 20), W[2])
    img.putpixel((17, 20), W[1])

    # Rows 21..26 (slender dark trunk with subtle natural curve)
    trunk_rows = [
        (21, 14, 17, [(15, W[4]), (16, W[2])]),
        (22, 14, 17, [(15, W[3]), (16, W[1])]),
        (23, 14, 18, [(15, W[3]), (16, W[2]), (17, W[1])]),
        (24, 15, 18, [(16, W[3]), (17, W[1])]),
        (25, 14, 18, [(15, W[3]), (16, W[2]), (17, W[1])]),
        (26, 14, 17, [(15, W[4]), (16, W[2])]),
    ]
    for y, x0, x1, inner in trunk_rows:
        hspan(draw, y, x0, x1, W[0])
        for x, shade in inner:
            img.putpixel((x, y), shade)

    # Rows 27..29 (flared root base planted into contact shadow)
    hspan(draw, 27, 13, 18, W[0])
    img.putpixel((14, 27), W[3])
    img.putpixel((15, 27), W[3])
    img.putpixel((16, 27), W[2])
    img.putpixel((17, 27), W[1])

    hspan(draw, 28, 12, 19, W[0])
    img.putpixel((13, 28), W[3])
    img.putpixel((14, 28), W[2])
    img.putpixel((15, 28), W[1])
    img.putpixel((17, 28), W[2])
    img.putpixel((18, 28), W[1])

    hspan(draw, 29, 12, 15, W[0])
    hspan(draw, 29, 17, 19, W[0])

    # 4. Crisp white/ivory thorns on outermost branch bends & slender trunk
    # Paired thorns jutting from outermost left branch elbow
    put_pixels(img, [(4, 15), (5, 17)], WHT[6])
    img.putpixel((5, 15), WHT[5])
    img.putpixel((6, 16), WHT[3])
    put_pixels(img, [(5, 16), (6, 17)], WHT[0])

    # Paired thorns jutting from outermost right branch elbow
    put_pixels(img, [(27, 15), (26, 17)], WHT[6])
    img.putpixel((26, 15), WHT[5])
    img.putpixel((25, 16), WHT[3])
    put_pixels(img, [(26, 16), (25, 17)], WHT[0])

    # Trunk thorn 1 (upper-left)
    img.putpixel((12, 21), WHT[6])
    img.putpixel((13, 21), WHT[5])
    img.putpixel((14, 22), WHT[3])
    img.putpixel((13, 22), WHT[0])

    # Trunk thorn 2 (mid-right)
    img.putpixel((20, 23), WHT[6])
    img.putpixel((19, 23), WHT[5])
    img.putpixel((18, 24), WHT[3])
    img.putpixel((19, 24), WHT[0])

    # Trunk thorn 3 (lower-left)
    img.putpixel((12, 25), WHT[6])
    img.putpixel((13, 25), WHT[5])
    img.putpixel((14, 26), WHT[3])
    img.putpixel((13, 26), WHT[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    allowed_rgb = set()
    for shades in PALETTE.values():
        for hex_color in shades:
            r, g, b, _ = hex_to_rgba(hex_color)
            allowed_rgb.add((r, g, b))

    width, height = img.size
    for y in range(height):
        for x in range(width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in PALETTE")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_umbrella_thorn_sapling()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-umbrella-thorn-sapling.png"), format="PNG")


if __name__ == "__main__":
    main()