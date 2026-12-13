import math
import os
import pathlib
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


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def allowed_rgb_set() -> set[tuple[int, int, int]]:
    s: set[tuple[int, int, int]] = set()
    for shades in PALETTE.values():
        for hx in shades:
            r, g, b, _ = hex_to_rgba(hx)
            s.add((r, g, b))
    return s


def validate_sprite(img: Image.Image, valid_rgbs: set[tuple[int, int, int]]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_split_coconut_charcoal() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def put(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 16:
            img.putpixel((x, y), col)

    def hspan(y: int, x0: int, x1: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            put(x, y, col)

    # Shorthand palette colors
    sh_deep = c("asphalt", 0)
    sh_soft = c("pavement", 0)

    dw0 = c("darkwood", 0)
    dw2 = c("darkwood", 2)

    w0 = c("wood", 0)
    w1 = c("wood", 1)
    w2 = c("wood", 2)
    w3 = c("wood", 3)
    w4 = c("wood", 4)
    w5 = c("wood", 5)
    w6 = c("wood", 6)

    cd1 = c("cedar", 1)
    cd2 = c("cedar", 2)
    cd3 = c("cedar", 3)
    cd4 = c("cedar", 4)
    cd5 = c("cedar", 5)
    cd6 = c("cedar", 6)

    k0 = c("kuro", 0)
    k1 = c("kuro", 1)
    k2 = c("kuro", 2)
    k3 = c("kuro", 3)
    k4 = c("kuro", 4)
    k5 = c("kuro", 5)

    br2 = c("brick", 2)
    or1 = c("orange", 1)
    or2 = c("orange", 2)
    or3 = c("orange", 3)
    or4 = c("orange", 4)

    # -------------------------------------------------------------------------
    # 1. Ground contact shadows under both split coconut halves (opaque only)
    # -------------------------------------------------------------------------
    # Left half shadow
    hspan(13, 3, 13, sh_soft)
    hspan(14, 4, 13, sh_soft)
    hspan(14, 5, 12, sh_deep)
    hspan(15, 5, 11, sh_soft)
    hspan(15, 6, 10, sh_deep)

    # Bridging shadow between the two halves
    hspan(13, 14, 17, sh_deep)
    hspan(14, 13, 17, sh_soft)

    # Right half shadow
    hspan(13, 18, 28, sh_soft)
    hspan(14, 18, 28, sh_soft)
    hspan(14, 19, 27, sh_deep)
    hspan(15, 19, 26, sh_soft)
    hspan(15, 20, 25, sh_deep)

    # -------------------------------------------------------------------------
    # 2. Right Half (x=16..30, y=3..14): Empty split coconut shell showing
    #    cracked tan rim, concave inner shell cup, and hairy brown husk front
    # -------------------------------------------------------------------------
    # Base silhouette outline of right half
    right_spans = [
        (3, 19, 26, w0),
        (4, 17, 28, w0),
        (5, 16, 29, w0),
        (6, 16, 29, w0),
        (7, 16, 29, w0),
        (8, 16, 29, w0),
        (9, 16, 29, w0),
        (10, 16, 29, dw0),
        (11, 17, 28, dw0),
        (12, 17, 28, dw0),
        (13, 18, 26, dw0),
        (14, 20, 25, dw0),
    ]
    for y, x0, x1, col in right_spans:
        hspan(y, x0, x1, col)
    # Left outline stays wood[0] where lit
    for y in range(10, 13):
        put(16 if y == 10 else 17, y, w0)
    put(18, 13, w0)

    # Hairy brown exterior front face of right half (y=8..13)
    draw.polygon([(17, 8), (28, 8), (27, 12), (25, 13), (19, 13), (17, 11)], fill=w3)
    # Top-left lit zone on brown husk
    for x, y, col in [
        (17, 7, w5),
        (17, 8, w5), (18, 8, w6),
        (17, 9, w4), (18, 9, w6), (19, 9, w5), (20, 9, w3), (21, 9, w5), (22, 9, w4), (23, 9, w4),
        (17, 10, w4), (18, 10, w5), (19, 10, w6), (20, 10, w5), (21, 10, w3), (22, 10, w5), (23, 10, w4),
        (18, 11, w4), (19, 11, w5), (20, 11, w5), (21, 11, w4), (22, 11, w2), (23, 11, w4),
        (18, 12, w2), (19, 12, w4), (20, 12, w4), (21, 12, w4), (22, 12, w3),
        (19, 13, w1), (20, 13, w2), (21, 13, w3), (22, 13, w3), (23, 13, w2),
    ]:
        put(x, y, col)

    # Right-side shadow and diagonal fibrous grooves on right half
    for x, y, col in [
        (28, 5, w3), (28, 6, w2),
        (27, 7, w3), (28, 7, w2),
        (26, 8, w3), (27, 8, w2), (28, 8, w1),
        (24, 9, w2), (25, 9, w3), (26, 9, w2), (27, 9, w1), (28, 9, w2),
        (24, 10, w3), (25, 10, w1), (26, 10, w2), (27, 10, w1), (28, 10, w1),
        (24, 11, w3), (25, 11, w2), (26, 11, w1), (27, 11, w1),
        (23, 12, w2), (24, 12, w2), (25, 12, w1), (26, 12, w1), (27, 12, dw0),
        (24, 13, w1), (25, 13, w1),
    ]:
        put(x, y, col)

    # Hairy husk fiber tufts poking out of right half silhouette
    put(29, 6, w1)
    put(30, 5, w0)
    put(29, 9, w1)
    put(30, 9, w0)
    put(28, 11, w1)
    put(29, 12, w0)
    put(16, 11, w1)

    # Split shell rim & concave woody inner hollow of right half (y=4..8)
    for x, y, col in [
        # Top-back rim
        (19, 4, cd6), (20, 4, cd6), (21, 4, cd5), (22, 4, cd5),
        (23, 4, cd4), (24, 4, cd4), (25, 4, cd3), (26, 4, cd3),
        # Left & right rim walls + concave hollow row y=5
        (17, 5, cd6), (18, 5, cd5),
        (19, 5, dw2), (20, 5, dw2), (21, 5, cd1), (22, 5, cd1),
        (23, 5, cd2), (24, 5, cd2), (25, 5, cd3), (26, 5, cd3),
        (27, 5, cd3),
        # Row y=6 (with jagged split notch at x=17)
        (17, 6, w3), (18, 6, cd5),
        (19, 6, dw2), (20, 6, cd1), (21, 6, cd2), (22, 6, cd2),
        (23, 6, cd3), (24, 6, cd3), (25, 6, cd4), (26, 6, cd3),
        (27, 6, cd3),
        # Row y=7
        (18, 7, cd6), (19, 7, cd5),
        (20, 7, cd2), (21, 7, cd3), (22, 7, cd3), (23, 7, cd4), (24, 7, cd4),
        (25, 7, cd4), (26, 7, cd3),
        # Front split lip row y=8 (with small crack notch at x=22)
        (19, 8, cd5), (20, 8, cd6), (21, 8, cd5), (22, 8, w3),
        (23, 8, cd4), (24, 8, cd4), (25, 8, cd3),
    ]:
        put(x, y, col)

    # -------------------------------------------------------------------------
    # 3. Left Half (x=1..15, y=1..14): Hairy brown coconut half filled with
    #    chunky black charcoal pieces and faint orange ember glow
    # -------------------------------------------------------------------------
    # Base silhouette of left coconut shell cup (y=3..14)
    left_spans = [
        (3, 2, 14, w0),
        (4, 2, 15, w0),
        (5, 2, 15, w0),
        (6, 2, 15, w0),
        (7, 2, 15, w0),
        (8, 2, 15, w0),
        (9, 2, 15, dw0),
        (10, 2, 15, dw0),
        (11, 3, 14, dw0),
        (12, 3, 13, dw0),
        (13, 4, 12, dw0),
        (14, 6, 10, dw0),
    ]
    for y, x0, x1, col in left_spans:
        hspan(y, x0, x1, col)
    for y in (9, 10):
        put(2, y, w0)
    for y in (11, 12):
        put(3, y, w0)
    put(4, 13, w0)

    # Hairy brown exterior front face of left half (y=7..13)
    draw.polygon([(3, 7), (14, 7), (13, 11), (11, 13), (5, 13), (3, 10)], fill=w3)

    # Top-left lit fibrous streaks + right/bottom husk shading on left half
    for x, y, col in [
        # Row 6-7 outer husk wrap
        (3, 6, w5), (14, 6, w2),
        (2, 7, w4), (3, 7, w6), (4, 7, w4), (13, 7, w3), (14, 7, w1),
        # Row 8
        (3, 8, w5), (4, 8, w6), (5, 8, w4), (6, 8, w5), (7, 8, w4),
        (8, 8, cd3), (9, 8, w3), (10, 8, w4), (11, 8, w2), (12, 8, w3), (13, 8, w2), (14, 8, w1),
        # Row 9
        (2, 9, w3), (3, 9, w5), (4, 9, w6), (5, 9, w5), (6, 9, w3), (7, 9, w5),
        (8, 9, w4), (9, 9, w3), (10, 9, w2), (11, 9, w3), (12, 9, w2), (13, 9, w1), (14, 9, w1),
        # Row 10
        (3, 10, w4), (4, 10, w5), (5, 10, w6), (6, 10, w4), (7, 10, w3),
        (8, 10, w4), (9, 10, w4), (10, 10, w3), (11, 10, w1), (12, 10, w2), (13, 10, w1), (14, 10, w1),
        # Row 11
        (4, 11, w4), (5, 11, w5), (6, 11, w5), (7, 11, w4), (8, 11, w2),
        (9, 11, w3), (10, 11, w3), (11, 11, w2), (12, 11, w1), (13, 11, w1),
        # Row 12
        (4, 12, w2), (5, 12, w3), (6, 12, w4), (7, 12, w4), (8, 12, w3),
        (9, 12, w2), (10, 12, w2), (11, 12, w1), (12, 12, w1),
        # Row 13
        (5, 13, w1), (6, 13, w2), (7, 13, w3), (8, 13, w2), (9, 13, w1), (10, 13, w1),
    ]:
        put(x, y, col)

    # Stiff hairy coconut husk wisps sticking out of left half silhouette
    put(2, 5, w2)
    put(1, 5, w0)
    put(1, 7, w1)
    put(1, 9, w0)
    put(2, 11, w1)

    # Split shell rim of left half (wrapping around charcoal pile)
    for x, y, col in [
        (3, 4, cd5), (14, 4, cd3),
        (3, 5, cd6), (14, 5, cd3),
        (4, 6, cd5), (13, 6, cd4),
        # Front cracked rim with V-notch at x=8
        (5, 7, cd6), (6, 7, cd5), (7, 7, cd5), (8, 7, k1),
        (9, 7, cd4), (10, 7, cd4), (11, 7, cd3), (12, 7, cd3),
    ]:
        put(x, y, col)

    # -------------------------------------------------------------------------
    # 4. Black Charcoal Pieces & Faint Orange Ember Glow inside Left Half
    # -------------------------------------------------------------------------
    # Charcoal silhouette base
    hspan(1, 6, 8, k0)
    hspan(1, 10, 12, k0)
    hspan(2, 4, 13, k0)
    hspan(3, 3, 14, k0)
    hspan(4, 4, 13, k0)
    hspan(5, 4, 13, k0)
    hspan(6, 5, 12, k0)

    # Faceted chunky black charcoal pieces + faint warm ember glow in crevices
    charcoal_pixels = [
        # Chunk 1 (top-left peak)
        (6, 2, k5), (7, 2, k4), (8, 2, k2),
        (6, 3, k3), (7, 3, k2), (8, 3, k1),
        # Chunk 2 (top-right peak)
        (10, 2, k4), (11, 2, k3), (12, 2, k1),
        (10, 3, k2), (11, 3, k2), (12, 3, k1),
        # Chunk 3 (far-left lump)
        (4, 3, k4), (5, 3, k3),
        (4, 4, k2), (5, 4, k1),
        # Chunk 4 (far-right lump)
        (13, 3, k3),
        (13, 4, k1),
        # Chunk 5 (front-left coal)
        (4, 5, k4), (5, 5, k3), (6, 5, k2),
        (5, 6, k2), (6, 6, k1),
        # Chunk 6 (mid-right coal)
        (10, 4, k4), (11, 4, k3), (12, 4, k2),
        (10, 5, br2), (11, 5, k2), (12, 5, k1),
        # Chunk 7 (front-center small coal)
        (9, 6, k3), (10, 6, k2), (11, 6, k1),
        # Faint orange ember glow tucked deep in crevices between chunks
        (9, 3, or1),
        (7, 4, or2), (8, 4, or3),
        (7, 5, br2), (8, 5, or4), (9, 5, or2),
        (8, 6, or1),
    ]
    for x, y, col in charcoal_pixels:
        put(x, y, col)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    valid_rgbs = allowed_rgb_set()
    sprite = draw_split_coconut_charcoal()
    if sprite.size != (32, 16):
        raise ValueError(f"Unexpected sprite size: {sprite.size}")
    validate_sprite(sprite, valid_rgbs)

    out_path = pathlib.Path(out_dir) / "fa-split-coconut-charcoal.png"
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()