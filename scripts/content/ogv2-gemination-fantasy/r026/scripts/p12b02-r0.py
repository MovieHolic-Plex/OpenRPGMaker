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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgb() -> set[tuple[int, int, int]]:
    allowed: set[tuple[int, int, int]] = set()
    for shades in PALETTE.values():
        for hx in shades:
            r, g, b, _ = hex_to_rgba(hx)
            allowed.add((r, g, b))
    return allowed


def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    allowed_rgb: set[tuple[int, int, int]],
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_fa_wild_giant_walnut() -> Image.Image:
    random.seed(2026)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Ramps: cha for ochre-brown walnut & broken shard, foliage & moss for leaves, ink/soil for contact shadow
    C = [hex_to_rgba(hx) for hx in PALETTE["cha"]]
    F = [hex_to_rgba(hx) for hx in PALETTE["foliage"]]
    M = [hex_to_rgba(hx) for hx in PALETTE["moss"]]
    S0 = hex_to_rgba(PALETTE["ink"][0])
    S1 = hex_to_rgba(PALETTE["soil"][0])

    def px(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        img.putpixel((x, y), col)

    def hspan(y: int, x0: int, x1: int, col: tuple[int, int, int, int]) -> None:
        draw.line([(x0, y), (x1, y)], fill=col)

    # 1. Ground contact shadows under the walnut and the separate broken shell piece
    hspan(15, 10, 15, S0)
    px(24, 14, S0)
    px(25, 15, S1)
    hspan(15, 26, 28, S0)
    px(29, 15, S1)

    # 2. Forest floor leaves fanning out underneath the walnut
    # Leaf A: upper-left forest green leaf pointing top-left
    hspan(3, 2, 3, F[0])
    hspan(4, 1, 4, F[0])
    px(2, 4, F[5])
    px(3, 4, F[4])
    px(1, 5, F[0])
    px(2, 5, F[6])
    px(3, 5, F[5])
    px(4, 5, F[2])
    px(2, 6, F[0])
    px(3, 6, F[3])
    px(2, 7, F[0])
    px(3, 7, F[2])
    px(3, 8, F[0])

    # Leaf B: lower-left/front olive-moss leaf lying flat under the front-left of the walnut
    hspan(9, 3, 4, M[0])
    px(2, 10, M[0])
    px(3, 10, M[3])
    px(4, 10, M[2])
    px(1, 11, M[0])
    px(2, 11, M[3])
    px(3, 11, M[3])
    px(4, 11, M[4])
    px(5, 11, M[1])
    px(1, 12, M[0])
    px(2, 12, M[4])
    px(3, 12, M[4])
    px(4, 12, M[2])
    px(5, 12, M[2])
    px(6, 12, M[1])
    px(2, 13, M[0])
    px(3, 13, M[2])
    px(4, 13, M[3])
    px(5, 13, M[2])
    px(6, 13, M[1])
    px(7, 13, M[1])
    hspan(14, 3, 5, M[0])
    px(6, 14, M[2])
    px(7, 14, M[2])
    px(8, 14, M[1])
    px(9, 14, M[1])
    hspan(15, 6, 9, M[0])

    # Leaf C: upper-right forest green leaf behind the walnut's pointed tip
    hspan(3, 24, 26, F[0])
    hspan(4, 22, 23, F[0])
    px(24, 4, F[4])
    px(25, 4, F[5])
    px(26, 4, F[6])
    px(27, 4, F[0])
    px(21, 5, F[0])
    px(22, 5, F[3])
    px(23, 5, F[4])
    px(24, 5, F[5])
    px(25, 5, F[4])
    px(26, 5, F[3])
    px(27, 5, F[0])
    px(21, 6, F[1])
    px(22, 6, F[3])
    px(23, 6, F[5])
    px(24, 6, F[3])
    px(25, 6, F[2])
    px(26, 6, F[0])
    px(22, 7, F[4])
    px(23, 7, F[3])
    px(24, 7, F[2])
    px(25, 7, F[0])
    px(22, 8, F[1])
    px(23, 8, F[2])
    px(24, 8, F[0])

    # Leaf D: lower-right forest green leaf under the right belly and across the gap
    hspan(10, 20, 21, F[0])
    px(20, 11, F[1])
    px(21, 11, F[3])
    px(22, 11, F[0])
    px(19, 12, F[1])
    px(20, 12, F[3])
    px(21, 12, F[4])
    px(22, 12, F[2])
    px(18, 13, F[1])
    px(19, 13, F[2])
    px(20, 13, F[4])
    px(21, 13, F[5])
    px(22, 13, F[3])
    px(23, 13, F[1])
    hspan(14, 16, 17, F[1])
    px(18, 14, F[2])
    hspan(14, 19, 20, F[3])
    px(21, 14, F[4])
    px(22, 14, F[2])
    px(23, 14, F[0])
    hspan(15, 16, 22, F[0])

    # 3. Giant whole, closed ochre-brown walnut (x=4..21, y=1..14)
    # Outer dark cha[0] silhouette scanlines + base top/front plane fills
    walnut_spans = [
        (1, 10, 15),
        (2, 8, 17),
        (3, 6, 18),
        (4, 5, 19),
        (5, 5, 20),
        (6, 4, 20),
        (7, 4, 21),
        (8, 4, 21),
        (9, 5, 20),
        (10, 5, 19),
        (11, 6, 19),
        (12, 7, 18),
        (13, 8, 17),
        (14, 10, 15),
    ]
    for y, x0, x1 in walnut_spans:
        hspan(y, x0, x1, C[0])

    # Top dome plane (y=2..6): top-left lit ochre ridges and curved walnut furrows
    top_rows = {
        2: (10, [C[6], C[7], C[6], C[4], C[5], C[4]]),
        3: (8, [C[6], C[7], C[7], C[6], C[4], C[6], C[5], C[3], C[4]]),
        4: (6, [C[5], C[6], C[3], C[6], C[7], C[6], C[3], C[6], C[5], C[4], C[3], C[4], C[3]]),
        5: (6, [C[5], C[3], C[6], C[6], C[6], C[3], C[5], C[4], C[5], C[4], C[2], C[4], C[3], C[2]]),
        6: (5, [C[6], C[2], C[3], C[5], C[5], C[4], C[5], C[6], C[5], C[4], C[2], C[4], C[3], C[2], C[2]]),
    }
    for y, (start_x, cols) in top_rows.items():
        for i, col in enumerate(cols):
            px(start_x + i, y, col)

    # Seam transition row y=7: left raised seam descending, upper seam crease, right raised seam to pointed apex
    row7_cols = [
        C[5], C[7], C[7],  # x=5..7: left raised seam ridge
        C[4], C[3], C[4], C[3], C[3], C[4], C[3], C[3], C[2], C[3],  # x=8..17: upper crease above front seam
        C[5], C[5], C[4],  # x=18..20: right raised seam ridge meeting pointed apex (21,7)
    ]
    for i, col in enumerate(row7_cols):
        px(5 + i, 7, col)

    # Continuous raised seam flange across front equator y=8 + undercut shadows at both ends
    row8_cols = [
        C[2], C[2],  # x=5..6: undercut shadow below left seam
        C[6], C[7], C[7], C[6], C[6], C[6], C[6], C[6], C[5], C[5], C[5], C[4],  # x=7..18: raised seam cord
        C[1], C[1],  # x=19..20: undercut shadow below right seam inside apex
    ]
    for i, col in enumerate(row8_cols):
        px(5 + i, 8, col)

    # Undercut cast shadow immediately beneath the raised seam (y=9)
    row9_cols = [
        C[4],  # x=6: lit left edge below flange
        C[2], C[2], C[2], C[2], C[2], C[2],  # x=7..12: dark under-seam groove
        C[1], C[1], C[1], C[1], C[1], C[1],  # x=13..18: deep shaded under-seam groove
        C[2],  # x=19: right edge
    ]
    for i, col in enumerate(row9_cols):
        px(6 + i, 9, col)

    # Lower front shell face (y=10..13): shaded 3D curvature and deep walnut wrinkles
    front_rows = {
        10: (6, [C[4], C[5], C[5], C[2], C[4], C[5], C[4], C[2], C[3], C[4], C[1], C[2], C[2]]),
        11: (7, [C[4], C[4], C[2], C[4], C[4], C[3], C[2], C[3], C[3], C[1], C[2], C[1]]),
        12: (8, [C[3], C[3], C[2], C[3], C[3], C[1], C[2], C[2], C[1], C[1]]),
        13: (10, [C[2], C[2], C[2], C[1], C[1], C[1]]),
    }
    for y, (start_x, cols) in front_rows.items():
        for i, col in enumerate(cols):
            px(start_x + i, y, col)

    # 4. Small separate broken walnut shell piece beside it on the right (x=23..30, y=9..14)
    hspan(9, 25, 26, C[0])
    # y=10: sharp lit jagged fracture rim + V-notch + right peak
    px(24, 10, C[0])
    px(25, 10, C[6])
    px(26, 10, C[5])
    hspan(10, 27, 29, C[0])
    # y=11: dark shadowed concave inner shell pocket & inner woody rib bounded by broken rims
    shard_11 = [C[0], C[6], C[2], C[1], C[3], C[1], C[5], C[0]]
    for i, col in enumerate(shard_11):
        px(23 + i, 11, col)
    # y=12: curved wrinkled brown outer shell front wall
    shard_12 = [C[0], C[5], C[6], C[4], C[2], C[4], C[3], C[0]]
    for i, col in enumerate(shard_12):
        px(23 + i, 12, col)
    # y=13: shaded lower curve of broken shell piece
    shard_13 = [C[0], C[4], C[3], C[2], C[2], C[1], C[0]]
    for i, col in enumerate(shard_13):
        px(24 + i, 13, col)
    # y=14: bottom outline
    hspan(14, 25, 29, C[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite = draw_fa_wild_giant_walnut()
    validate_sprite(sprite, (32, 16), allowed_rgb)
    sprite.save(os.path.join(out_dir, "fa-wild-giant-walnut.png"), format="PNG")


if __name__ == "__main__":
    main()