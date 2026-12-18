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


RAMPS = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for c in shades
}


def fill_span(draw: ImageDraw.ImageDraw, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    if x0 == x1:
        draw.point((x0, y), fill=color)
    else:
        draw.rectangle([x0, y, x1, y], fill=color)


def draw_iron_pear_weight() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    K = RAMPS["kuro"]
    S = RAMPS["steel"]
    CW = RAMPS["coolwhite"]
    IB = RAMPS["ibushi"]
    AS = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under the flat heel (shifted slightly bottom-right)
    contact_shadow = [
        (26, 25, 25, AS[2]),
        (27, 6, 6, AS[2]),
        (27, 7, 7, AS[1]),
        (27, 24, 25, AS[1]),
        (27, 26, 26, AS[2]),
        (28, 7, 7, AS[2]),
        (28, 8, 10, AS[1]),
        (28, 21, 24, AS[1]),
        (28, 25, 26, AS[2]),
        (29, 9, 10, AS[2]),
        (29, 11, 22, AS[1]),
        (29, 23, 25, AS[2]),
        (30, 12, 22, AS[2]),
    ]
    for y, x0, x1, col in contact_shadow:
        fill_span(draw, y, x0, x1, col)

    # 2. Thumb-thick lifting loop above (3/4 top-down view with clear top arch & inner opening)
    loop_spans = [
        # y = 1: top outline of loop
        (1, 13, 18, K[0]),
        # y = 2: sunlit top arch of thick loop
        (2, 11, 12, K[0]),
        (2, 13, 13, S[5]),
        (2, 14, 14, S[6]),
        (2, 15, 15, S[5]),
        (2, 16, 16, K[6]),
        (2, 17, 17, K[5]),
        (2, 18, 18, K[4]),
        (2, 19, 20, K[0]),
        # y = 3: thick cylindrical top plane of loop
        (3, 10, 10, K[0]),
        (3, 11, 11, S[4]),
        (3, 12, 12, S[5]),
        (3, 13, 13, K[6]),
        (3, 14, 15, K[5]),
        (3, 16, 17, K[4]),
        (3, 18, 19, K[3]),
        (3, 20, 20, K[2]),
        (3, 21, 21, K[0]),
        # y = 4: upper shoulders & underside border above hole
        (4, 9, 9, K[0]),
        (4, 10, 10, S[5]),
        (4, 11, 11, K[5]),
        (4, 12, 12, K[4]),
        (4, 13, 13, K[2]),
        (4, 14, 17, K[0]),
        (4, 18, 18, K[2]),
        (4, 19, 19, K[4]),
        (4, 20, 20, K[3]),
        (4, 21, 21, K[1]),
        (4, 22, 22, K[0]),
        # y = 5..7: left & right thumb-thick loop arms flanking transparent hole (x = 14..17)
        (5, 9, 9, K[0]),
        (5, 10, 10, K[6]),
        (5, 11, 11, K[5]),
        (5, 12, 12, K[3]),
        (5, 13, 13, K[0]),
        (5, 18, 18, K[0]),
        (5, 19, 19, K[5]),
        (5, 20, 20, K[3]),
        (5, 21, 21, K[1]),
        (5, 22, 22, K[0]),
        (6, 9, 9, K[0]),
        (6, 10, 10, K[5]),
        (6, 11, 11, K[4]),
        (6, 12, 12, K[2]),
        (6, 13, 13, K[0]),
        (6, 18, 18, K[0]),
        (6, 19, 19, K[5]),
        (6, 20, 20, K[3]),
        (6, 21, 21, K[1]),
        (6, 22, 22, K[0]),
        (7, 10, 10, K[0]),
        (7, 11, 11, K[5]),
        (7, 12, 12, K[3]),
        (7, 13, 13, K[0]),
        (7, 18, 18, K[0]),
        (7, 19, 19, K[4]),
        (7, 20, 20, K[2]),
        (7, 21, 21, K[0]),
        # y = 8: pinched base of loop closing bottom of hole
        (8, 11, 11, K[0]),
        (8, 12, 12, K[4]),
        (8, 13, 13, K[3]),
        (8, 14, 17, K[0]),
        (8, 18, 18, K[3]),
        (8, 19, 19, K[2]),
        (8, 20, 20, K[0]),
    ]
    for y, x0, x1, col in loop_spans:
        fill_span(draw, y, x0, x1, col)

    # 3. 3/4 Top crown plateau & seated loop collar (y = 9..12)
    crown_spans = [
        (9, 10, 10, K[0]),
        (9, 11, 12, K[4]),
        (9, 13, 13, K[3]),
        (9, 14, 14, S[4]),
        (9, 15, 16, K[5]),
        (9, 17, 17, K[4]),
        (9, 18, 18, K[3]),
        (9, 19, 19, K[2]),
        (9, 20, 20, K[1]),
        (9, 21, 21, K[0]),
        (10, 10, 10, K[0]),
        (10, 11, 11, K[6]),
        (10, 12, 13, K[2]),
        (10, 14, 14, K[3]),
        (10, 15, 16, K[2]),
        (10, 17, 19, K[1]),
        (10, 20, 20, K[3]),
        (10, 21, 21, K[0]),
        (11, 9, 9, K[0]),
        (11, 10, 10, K[5]),
        (11, 11, 12, K[6]),
        (11, 13, 15, K[5]),
        (11, 16, 17, K[4]),
        (11, 18, 19, K[2]),
        (11, 20, 20, K[3]),
        (11, 21, 21, K[2]),
        (11, 22, 22, K[0]),
        (12, 9, 9, K[0]),
        (12, 10, 10, K[5]),
        (12, 11, 13, K[6]),
        (12, 14, 15, K[5]),
        (12, 16, 17, K[4]),
        (12, 18, 19, K[3]),
        (12, 20, 21, K[2]),
        (12, 22, 22, K[0]),
    ]
    for y, x0, x1, col in crown_spans:
        fill_span(draw, y, x0, x1, col)

    # 4. Pear body (sloping upper shoulder dome -> plump cast-iron belly -> under-belly tuck)
    body_spans = [
        (13, 8, 8, K[0]),
        (13, 9, 10, K[5]),
        (13, 11, 11, K[4]),
        (13, 12, 13, K[3]),
        (13, 14, 14, K[4]),
        (13, 15, 17, K[3]),
        (13, 18, 20, K[2]),
        (13, 21, 21, K[1]),
        (13, 22, 22, K[2]),
        (13, 23, 23, K[0]),
        (14, 7, 7, K[0]),
        (14, 8, 8, K[4]),
        (14, 9, 11, K[5]),
        (14, 12, 14, K[4]),
        (14, 15, 17, K[3]),
        (14, 18, 18, K[2]),
        (14, 19, 19, K[3]),
        (14, 20, 20, K[2]),
        (14, 21, 22, K[1]),
        (14, 23, 23, K[2]),
        (14, 24, 24, K[0]),
        (15, 6, 6, K[0]),
        (15, 7, 7, K[4]),
        (15, 8, 10, K[5]),
        (15, 11, 14, K[5]),
        (15, 15, 15, K[4]),
        (15, 16, 18, K[3]),
        (15, 19, 20, K[2]),
        (15, 21, 23, K[1]),
        (15, 24, 24, K[2]),
        (15, 25, 25, K[0]),
        (16, 5, 5, K[0]),
        (16, 6, 6, K[4]),
        (16, 7, 8, K[5]),
        (16, 9, 15, K[4]),
        (16, 16, 16, K[4]),
        (16, 17, 18, K[3]),
        (16, 19, 20, K[2]),
        (16, 21, 24, K[1]),
        (16, 25, 25, K[2]),
        (16, 26, 26, K[0]),
        (17, 5, 5, K[0]),
        (17, 6, 6, K[4]),
        (17, 7, 7, K[5]),
        (17, 8, 16, K[4]),
        (17, 17, 19, K[3]),
        (17, 20, 21, K[2]),
        (17, 22, 24, K[1]),
        (17, 25, 25, K[2]),
        (17, 26, 26, K[0]),
        (18, 4, 4, K[0]),
        (18, 5, 5, K[3]),
        (18, 6, 6, K[4]),
        (18, 7, 7, K[5]),
        (18, 8, 16, K[4]),
        (18, 17, 18, K[3]),
        (18, 19, 21, K[2]),
        (18, 22, 25, K[1]),
        (18, 26, 26, K[2]),
        (18, 27, 27, K[0]),
        (19, 4, 4, K[0]),
        (19, 5, 5, K[3]),
        (19, 6, 7, K[4]),
        (19, 8, 16, K[4]),
        (19, 17, 17, K[3]),
        (19, 18, 20, K[2]),
        (19, 21, 25, K[1]),
        (19, 26, 26, K[2]),
        (19, 27, 27, K[0]),
        (20, 4, 4, K[0]),
        (20, 5, 6, K[3]),
        (20, 7, 7, K[4]),
        (20, 8, 15, K[4]),
        (20, 16, 16, K[3]),
        (20, 17, 20, K[2]),
        (20, 21, 25, K[1]),
        (20, 26, 26, K[2]),
        (20, 27, 27, K[0]),
        (21, 4, 4, K[0]),
        (21, 5, 5, K[2]),
        (21, 6, 7, K[3]),
        (21, 8, 13, K[4]),
        (21, 14, 15, K[3]),
        (21, 16, 18, K[2]),
        (21, 19, 25, K[1]),
        (21, 26, 26, K[2]),
        (21, 27, 27, K[0]),
        (22, 5, 5, K[0]),
        (22, 6, 6, K[2]),
        (22, 7, 9, K[3]),
        (22, 10, 10, K[4]),
        (22, 11, 12, K[3]),
        (22, 13, 15, K[2]),
        (22, 16, 24, K[1]),
        (22, 25, 25, K[2]),
        (22, 26, 26, K[0]),
        (23, 6, 7, K[0]),
        (23, 8, 12, K[2]),
        (23, 13, 23, K[1]),
        (23, 24, 25, K[0]),
        (24, 8, 8, K[0]),
        (24, 9, 11, K[2]),
        (24, 12, 22, K[1]),
        (24, 23, 23, K[0]),
    ]
    for y, x0, x1, col in body_spans:
        fill_span(draw, y, x0, x1, col)

    # Subtle matte cast-iron pitting flecks on the unpolished flank
    cast_iron_flecks = [
        (19, 13, IB[2]),
        (15, 14, IB[3]),
        (17, 15, IB[2]),
        (21, 16, IB[1]),
        (18, 17, IB[2]),
        (20, 18, IB[2]),
        (18, 19, IB[2]),
        (19, 20, IB[1]),
    ]
    for x, y, col in cast_iron_flecks:
        draw.point((x, y), fill=col)

    # 5. Polished wear patch on the front-left/center belly (smooth bright metallic sheen)
    wear_patch_spans = [
        (15, 11, 11, K[6]),
        (15, 12, 12, S[4]),
        (15, 13, 13, K[6]),
        (16, 9, 9, S[3]),
        (16, 10, 10, S[5]),
        (16, 11, 12, S[6]),
        (16, 13, 13, S[5]),
        (16, 14, 14, S[4]),
        (16, 15, 15, K[5]),
        (17, 8, 8, S[3]),
        (17, 9, 9, S[5]),
        (17, 10, 10, S[6]),
        (17, 11, 11, CW[5]),
        (17, 12, 12, CW[4]),
        (17, 13, 13, S[6]),
        (17, 14, 14, S[5]),
        (17, 15, 15, S[4]),
        (17, 16, 16, S[3]),
        (18, 8, 8, S[4]),
        (18, 9, 9, S[5]),
        (18, 10, 10, S[6]),
        (18, 11, 11, CW[4]),
        (18, 12, 12, S[6]),
        (18, 13, 14, S[5]),
        (18, 15, 15, S[4]),
        (18, 16, 16, S[3]),
        (19, 8, 8, S[3]),
        (19, 9, 9, S[4]),
        (19, 10, 10, S[5]),
        (19, 11, 11, S[6]),
        (19, 12, 13, S[5]),
        (19, 14, 14, S[4]),
        (19, 15, 15, S[3]),
        (20, 8, 8, S[3]),
        (20, 9, 9, S[4]),
        (20, 10, 11, S[5]),
        (20, 12, 13, S[4]),
        (20, 14, 14, S[3]),
        (21, 9, 9, S[3]),
        (21, 10, 11, S[4]),
        (21, 12, 12, S[3]),
    ]
    for y, x0, x1, col in wear_patch_spans:
        fill_span(draw, y, x0, x1, col)

    # 6. Flat circular standing heel at the base (3/4 cylindrical foot rim & elliptical base)
    heel_spans = [
        (25, 7, 7, K[0]),
        (25, 8, 8, K[5]),
        (25, 9, 9, K[4]),
        (25, 10, 10, K[2]),
        (25, 11, 20, K[0]),
        (25, 21, 22, K[1]),
        (25, 23, 23, K[2]),
        (25, 24, 24, K[0]),
        (26, 7, 7, K[0]),
        (26, 8, 9, K[4]),
        (26, 10, 14, K[3]),
        (26, 15, 17, K[2]),
        (26, 18, 23, K[1]),
        (26, 24, 24, K[0]),
        (27, 8, 10, K[0]),
        (27, 11, 12, K[3]),
        (27, 13, 15, K[2]),
        (27, 16, 20, K[1]),
        (27, 21, 23, K[0]),
        (28, 11, 20, K[0]),
    ]
    for y, x0, x1, col in heel_spans:
        fill_span(draw, y, x0, x1, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-iron-pear-weight"
    sprite = draw_iron_pear_weight()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()