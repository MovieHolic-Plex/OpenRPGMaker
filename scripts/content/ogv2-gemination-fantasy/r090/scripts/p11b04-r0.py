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


ALLOWED_RGB = {
    hex_to_rgba(color)[:3]
    for ramp in PALETTE.values()
    for color in ramp
}


def c(ramp_name: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp_name][idx])


def hspan(draw: ImageDraw.ImageDraw, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    draw.rectangle([x0, y, x1, y], fill=color)


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    img.putpixel((x, y), color)


def draw_onion_soup_loaf_rack() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Shorthand material ramps
    W = [c("wood", i) for i in range(7)]
    O = [c("orange", i) for i in range(6)]
    CR = [c("cream", i) for i in range(7)]
    SOUP = [c("floorwood", i) for i in range(6)]
    ST = [c("steel", i) for i in range(7)]
    SH = [c("asphalt", i) for i in range(3)]

    # 1. Ground contact shadows (opaque pixels only, top-left lighting casts down-right)
    hspan(draw, 27, 5, 18, SH[0])
    hspan(draw, 27, 23, 24, SH[1])

    hspan(draw, 28, 5, 6, SH[0])
    hspan(draw, 28, 7, 16, SH[1])
    hspan(draw, 28, 17, 18, SH[0])
    hspan(draw, 28, 23, 24, SH[0])
    hspan(draw, 28, 28, 29, SH[1])

    hspan(draw, 29, 2, 4, SH[0])
    put(img, 5, 29, SH[1])
    put(img, 19, 29, SH[1])
    hspan(draw, 29, 20, 22, SH[0])
    hspan(draw, 29, 23, 24, SH[1])
    hspan(draw, 29, 25, 27, SH[0])
    hspan(draw, 29, 28, 29, SH[1])

    # 2. Round bread loaf bowl body (sits inside cradle, x=3..20, y=2..22)
    # Outer golden crust silhouette
    hspan(draw, 2, 8, 15, O[0])
    hspan(draw, 3, 6, 17, O[0])
    hspan(draw, 4, 5, 18, O[0])
    for y in range(5, 7):
        hspan(draw, y, 4, 19, O[0])
    for y in range(7, 13):
        hspan(draw, y, 3, 20, O[0])
    for y in range(13, 17):
        hspan(draw, y, 4, 19, O[0])

    # Crust fill on upper shoulder and front belly
    hspan(draw, 3, 8, 11, O[5])
    hspan(draw, 3, 12, 15, O[4])

    hspan(draw, 4, 6, 7, O[5])
    hspan(draw, 4, 16, 17, O[3])

    put(img, 5, 5, O[5])
    put(img, 18, 5, O[3])

    put(img, 5, 6, O[5])
    put(img, 18, 6, O[3])

    for y in range(7, 11):
        put(img, 4, y, O[5] if y <= 8 else O[4])
        put(img, 19, y, O[2])

    hspan(draw, 11, 4, 5, O[4])
    hspan(draw, 11, 18, 19, O[2])

    hspan(draw, 12, 4, 5, O[5])
    hspan(draw, 12, 6, 7, O[4])
    hspan(draw, 12, 16, 17, O[3])
    hspan(draw, 12, 18, 19, O[2])

    # Front rounded face of bread loaf above crossbar (y=13..16)
    hspan(draw, 13, 5, 6, O[5])
    put(img, 7, 13, O[4])
    hspan(draw, 13, 8, 11, O[3])   # Crisp toasted rim right below cut crumb
    hspan(draw, 13, 12, 15, O[2])
    put(img, 16, 13, O[3])
    hspan(draw, 13, 17, 18, O[2])

    hspan(draw, 14, 5, 9, O[4])
    hspan(draw, 14, 10, 14, O[3])
    hspan(draw, 14, 15, 17, O[2])
    put(img, 18, 14, O[1])

    hspan(draw, 15, 5, 8, O[4])
    hspan(draw, 15, 9, 10, O[3])
    hspan(draw, 15, 11, 12, O[1])  # Baker's crust score crease
    hspan(draw, 15, 13, 15, O[3])
    hspan(draw, 15, 16, 17, O[2])
    put(img, 18, 15, O[1])

    hspan(draw, 16, 5, 10, O[3])
    hspan(draw, 16, 11, 12, O[4])  # Toasted lower lip of baker's score
    put(img, 13, 16, O[1])
    hspan(draw, 16, 14, 16, O[2])
    hspan(draw, 16, 17, 18, O[1])

    # 3. Cut bread-crumb rim & recessed inner wall on top plane (y=4..12)
    hspan(draw, 4, 8, 12, CR[5])
    hspan(draw, 4, 13, 15, CR[4])

    put(img, 6, 5, CR[6])
    put(img, 7, 5, CR[5])
    # Shaded inner vertical bread wall dipping down into soup (lit from top-left)
    hspan(draw, 5, 8, 11, CR[1])
    hspan(draw, 5, 12, 15, CR[2])
    put(img, 16, 5, CR[4])
    put(img, 17, 5, CR[3])

    put(img, 5, 6, CR[6])
    put(img, 6, 6, CR[1])
    put(img, 17, 6, CR[3])

    for y in (7, 8, 9):
        put(img, 5, y, CR[6] if y == 7 else CR[5])
        put(img, 18, y, CR[4] if y == 7 else CR[3])

    put(img, 5, 10, CR[5])
    put(img, 6, 10, CR[4])
    put(img, 17, 10, CR[3])
    put(img, 18, 10, CR[2])

    put(img, 6, 11, CR[5])
    put(img, 7, 11, CR[4])
    put(img, 8, 11, CR[5])
    put(img, 15, 11, CR[4])
    put(img, 16, 11, CR[3])
    put(img, 17, 11, CR[2])

    hspan(draw, 12, 8, 10, CR[5])
    put(img, 9, 12, CR[3])  # Tiny crumb pore texture
    hspan(draw, 12, 11, 13, CR[4])
    hspan(draw, 12, 14, 15, CR[3])

    # 4. Deep brown onion soup pool inside hollowed loaf (x=6..17, y=6..11)
    # Row 6
    hspan(draw, 6, 7, 9, SOUP[0])
    hspan(draw, 6, 10, 14, SOUP[1])
    hspan(draw, 6, 15, 16, SOUP[2])

    # Row 7
    put(img, 6, 7, SOUP[0])
    put(img, 7, 7, CR[5])        # Glossy liquid specular highlight
    put(img, 8, 7, SOUP[1])
    put(img, 9, 7, SOUP[4])      # Caramelized onion ribbon 1
    put(img, 10, 7, SOUP[5])
    hspan(draw, 7, 11, 12, SOUP[1])
    put(img, 13, 7, SOUP[3])     # Caramelized onion ribbon 2
    put(img, 14, 7, SOUP[4])
    hspan(draw, 7, 15, 16, SOUP[2])
    put(img, 17, 7, SOUP[1])

    # Row 8
    put(img, 6, 8, SOUP[0])
    put(img, 7, 8, SOUP[1])
    put(img, 8, 8, SOUP[5])      # Onion ribbon 1 curve
    put(img, 9, 8, SOUP[1])
    put(img, 10, 8, SOUP[2])
    put(img, 11, 8, SOUP[3])
    put(img, 12, 8, SOUP[2])
    put(img, 13, 8, SOUP[1])
    put(img, 14, 8, SOUP[5])     # Onion ribbon 2 highlight
    put(img, 15, 8, SOUP[4])
    hspan(draw, 8, 16, 17, SOUP[2])

    # Row 9
    put(img, 6, 9, SOUP[1])
    put(img, 7, 9, SOUP[2])
    put(img, 8, 9, SOUP[4])      # Onion ribbon 1 lower arc
    put(img, 9, 9, SOUP[5])
    put(img, 10, 9, SOUP[3])
    put(img, 11, 9, SOUP[1])
    put(img, 12, 9, SOUP[2])
    put(img, 13, 9, SOUP[4])     # Onion ribbon 2 lower tail
    put(img, 14, 9, SOUP[3])
    hspan(draw, 9, 15, 16, SOUP[2])
    put(img, 17, 9, SOUP[1])

    # Row 10
    hspan(draw, 10, 7, 8, SOUP[1])
    put(img, 9, 10, SOUP[2])
    put(img, 10, 10, SOUP[3])    # Submerged onion slice
    put(img, 11, 10, SOUP[4])
    hspan(draw, 10, 12, 14, SOUP[2])
    hspan(draw, 10, 15, 16, SOUP[1])

    # Row 11
    put(img, 9, 11, SOUP[1])
    hspan(draw, 11, 10, 11, SOUP[2])
    put(img, 12, 11, SOUP[3])
    put(img, 13, 11, SOUP[2])
    put(img, 14, 11, SOUP[1])

    # 5. Squat wooden cradle / rack (3/4 top-down view, x=1..22, y=12..28)
    # Side cradle arms extending front-to-back along left and right flanks
    hspan(draw, 12, 1, 2, W[0])
    hspan(draw, 12, 21, 22, W[0])

    for y in (13, 14, 15):
        put(img, 1, y, W[0])
        put(img, 2, y, W[5] if y <= 14 else W[4])
        put(img, 3, y, W[4] if y <= 14 else W[3])
        if y >= 14:
            put(img, 4, y, W[0])

        if y >= 14:
            put(img, 19, y, W[0])
        put(img, 20, y, W[4] if y == 13 else W[3])
        put(img, 21, y, W[3] if y == 13 else W[2])
        put(img, 22, y, W[0])

    # Front corner post top planes (y=16)
    put(img, 1, 16, W[0])
    put(img, 2, 16, W[5])
    put(img, 3, 16, W[4])
    put(img, 4, 16, W[0])

    put(img, 19, 16, W[0])
    put(img, 20, 16, W[4])
    put(img, 21, 16, W[3])
    put(img, 22, 16, W[0])

    # Left & right vertical front posts + feet (y=17..28)
    for y in range(17, 28):
        put(img, 1, y, W[0])
        put(img, 2, y, W[4] if y < 26 else W[3])
        put(img, 3, y, W[3] if y < 26 else W[2])
        put(img, 4, y, W[0])

        put(img, 19, y, W[0])
        put(img, 20, y, W[3] if y < 25 else W[2])
        put(img, 21, y, W[2] if y < 24 else W[1])
        put(img, 22, y, W[0])

    hspan(draw, 28, 1, 4, W[0])
    hspan(draw, 28, 19, 22, W[0])

    # Upper front horizontal retaining crossbar (y=17..20, mortised seamlessly into posts)
    hspan(draw, 17, 4, 19, W[0])
    # Lit top plane of upper crossbar (y=18)
    hspan(draw, 18, 2, 10, W[5])
    hspan(draw, 18, 11, 17, W[4])
    hspan(draw, 18, 18, 21, W[3])
    # Front face of upper crossbar with wood grain & steel joinery pins (y=19)
    put(img, 2, 19, W[4])
    put(img, 3, 19, ST[4])
    hspan(draw, 19, 4, 12, W[3])
    hspan(draw, 19, 6, 8, W[4])
    hspan(draw, 19, 13, 19, W[2])
    hspan(draw, 19, 16, 17, W[1])
    put(img, 20, 19, ST[3])
    put(img, 21, 19, W[2])
    # Bottom outline of upper crossbar (y=20)
    hspan(draw, 20, 4, 19, W[0])

    # Open cradle slot between rails: recessed wooden base slats + lower belly of bread loaf (y=21..22)
    hspan(draw, 21, 5, 6, W[1])
    put(img, 7, 21, O[0])
    hspan(draw, 21, 8, 11, O[2])
    hspan(draw, 21, 12, 15, O[1])
    put(img, 16, 21, O[0])
    hspan(draw, 21, 17, 18, W[1])

    hspan(draw, 22, 5, 7, W[2])
    put(img, 6, 22, W[1])
    put(img, 8, 22, O[0])
    hspan(draw, 22, 9, 14, O[1])
    put(img, 15, 22, O[0])
    hspan(draw, 22, 16, 18, W[2])
    put(img, 17, 22, W[1])

    # Bottom slatted base beam (y=23..26)
    hspan(draw, 23, 4, 19, W[0])
    # Top bevel of base beam with cradle slat seams (y=24)
    hspan(draw, 24, 2, 9, W[4])
    hspan(draw, 24, 10, 15, W[3])
    hspan(draw, 24, 16, 21, W[2])
    for sx in (8, 12, 16):
        put(img, sx, 24, W[1])
    # Front face of base beam with lower steel joinery pins (y=25)
    put(img, 2, 25, W[3])
    put(img, 3, 25, ST[4])
    hspan(draw, 25, 4, 10, W[3])
    hspan(draw, 25, 11, 16, W[2])
    hspan(draw, 25, 17, 19, W[1])
    for sx in (8, 12, 16):
        put(img, sx, 25, W[1])
    put(img, 20, 25, ST[3])
    put(img, 21, 25, W[1])
    # Bottom outline of base beam (y=26)
    hspan(draw, 26, 4, 19, W[0])

    # 6. Round bread lid leaning beside the rack on the right (x=21..30, y=13..28)
    # Shows pale cut-crumb underside angled left toward rack + golden crusty dome cap on right
    lid_rows = {
        13: (22, 24, [], []),
        14: (21, 26, [(22, CR[5])], [(23, O[5]), (24, O[4])]),
        15: (21, 27, [(22, CR[5]), (23, CR[4])], [(24, O[5]), (25, O[4]), (26, O[3])]),
        16: (21, 28, [(22, CR[5]), (23, CR[4])], [(24, O[4]), (25, O[5]), (26, O[4]), (27, O[3])]),
        17: (22, 29, [(23, CR[5]), (24, CR[4])], [(25, O[4]), (26, O[4]), (27, O[1]), (28, O[3])]),
        18: (22, 29, [(23, CR[4]), (24, CR[3])], [(25, O[3]), (26, O[4]), (27, O[5]), (28, O[2])]),
        19: (22, 30, [(23, CR[4]), (24, CR[4]), (25, CR[3])], [(26, O[3]), (27, O[4]), (28, O[1]), (29, O[2])]),
        20: (23, 30, [(24, CR[4]), (25, CR[3])], [(26, O[3]), (27, O[3]), (28, O[1]), (29, O[2])]),
        21: (23, 30, [(24, CR[3]), (25, CR[4]), (26, CR[2])], [(27, O[3]), (28, O[2]), (29, O[2])]),
        22: (23, 30, [(24, CR[3]), (25, CR[3]), (26, CR[2])], [(27, O[3]), (28, O[2]), (29, O[1])]),
        23: (24, 29, [(25, CR[3]), (26, CR[2])], [(27, O[2]), (28, O[1])]),
        24: (24, 29, [(25, CR[2]), (26, CR[2])], [(27, O[2]), (28, O[1])]),
        25: (24, 29, [(25, CR[2]), (26, CR[1])], [(27, O[1]), (28, O[1])]),
        26: (25, 28, [(26, CR[1])], [(27, O[1])]),
        27: (25, 28, [], [(26, O[1]), (27, O[1])]),
        28: (25, 27, [], []),
    }

    for y, (x_left, x_right, crumb_px, crust_px) in lid_rows.items():
        hspan(draw, y, x_left, x_right, O[0])
        for x, col in crumb_px:
            put(img, x, y, col)
        for x, col in crust_px:
            put(img, x, y, col)

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    width, height = img.size
    for y in range(height):
        for x in range(width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_onion_soup_loaf_rack()
    verify_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-onion-soup-loaf-rack.png"))


if __name__ == "__main__":
    main()