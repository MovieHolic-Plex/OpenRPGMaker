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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PALETTE.values() for (r, g, b, _) in ramp}


def hspan(px, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px[x, y] = color


def rect_fill(px, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = color


def draw_giant_wingnut() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    st = PALETTE["steel"]
    kr = PALETTE["kuro"]
    sh = PALETTE["asphalt"]

    # 1. Ground contact shadow strictly beneath the central hexagonal base (top-left light -> slight right offset)
    hspan(px, 12, 10, 22, sh[2])
    px[21, 12] = sh[1]
    hspan(px, 13, 10, 22, sh[2])
    hspan(px, 13, 11, 21, sh[1])
    hspan(px, 14, 11, 21, sh[2])
    hspan(px, 14, 12, 20, sh[1])
    hspan(px, 15, 12, 20, sh[2])
    hspan(px, 15, 13, 19, sh[1])

    # 2. Left broad upturned butterfly wing (rises diagonally up and out: x=1..10, y=0..10)
    draw.polygon([(2, 1), (5, 1), (9, 4), (9, 9), (6, 9), (3, 8), (2, 6)], fill=st[3])

    # Left wing 3/4 top thickness plane & specular front-top bevel
    hspan(px, 1, 2, 3, st[6])
    hspan(px, 1, 4, 5, st[5])
    px[2, 2] = st[6]
    hspan(px, 2, 3, 6, st[5])
    px[7, 2] = st[4]
    px[2, 3] = st[5]
    hspan(px, 3, 3, 5, st[6])
    px[6, 3] = st[5]
    hspan(px, 3, 7, 8, st[4])
    hspan(px, 4, 6, 7, st[6])
    px[8, 4] = st[5]
    px[9, 4] = st[4]
    px[7, 5] = st[6]
    px[8, 5] = st[5]
    px[9, 5] = st[4]
    px[8, 6] = st[5]
    px[9, 6] = st[4]

    # Left wing vertical front flange & recessed forged inner web
    hspan(px, 4, 2, 3, st[4])
    px[4, 4] = st[2]
    px[5, 4] = st[3]
    px[2, 5] = st[4]
    px[3, 5] = st[3]
    px[4, 5] = st[1]
    px[5, 5] = st[2]
    px[6, 5] = st[3]
    px[3, 6] = st[4]
    px[4, 6] = st[1]
    hspan(px, 6, 5, 6, st[2])
    px[7, 6] = st[3]
    px[3, 7] = st[4]
    px[4, 7] = st[3]
    hspan(px, 7, 5, 6, st[2])
    px[7, 7] = st[3]
    hspan(px, 7, 8, 9, st[4])
    hspan(px, 8, 4, 5, st[4])
    px[6, 8] = st[2]
    hspan(px, 8, 7, 8, st[3])
    px[9, 8] = st[4]
    hspan(px, 9, 6, 8, st[4])
    px[9, 9] = st[3]

    # Left wing steel[0] perimeter outline & shoulder seam
    hspan(px, 0, 2, 5, st[0])
    hspan(px, 1, 6, 7, st[0])
    px[8, 2] = st[0]
    px[9, 3] = st[0]
    px[10, 4] = st[0]
    for y in range(1, 6):
        px[1, y] = st[0]
    px[2, 6] = st[0]
    px[2, 7] = st[0]
    px[3, 8] = st[0]
    hspan(px, 9, 4, 5, st[0])
    hspan(px, 10, 6, 10, st[0])
    for y in range(5, 10):
        px[10, y] = st[1]

    # 3. Right broad upturned butterfly wing (rises diagonally up and out: x=21..30, y=0..10)
    draw.polygon([(26, 1), (29, 1), (29, 6), (28, 8), (25, 9), (22, 9), (22, 4)], fill=st[2])

    # Right wing 3/4 top thickness plane (faces upward toward top-left sky light)
    hspan(px, 1, 26, 27, st[5])
    hspan(px, 1, 28, 29, st[4])
    hspan(px, 2, 24, 25, st[5])
    hspan(px, 2, 26, 28, st[4])
    px[29, 2] = st[3]
    hspan(px, 3, 23, 24, st[5])
    px[25, 3] = st[4]
    hspan(px, 3, 26, 27, st[5])
    px[28, 3] = st[4]
    px[29, 3] = st[2]
    px[22, 4] = st[4]
    hspan(px, 4, 23, 25, st[5])
    px[26, 4] = st[3]
    hspan(px, 4, 27, 29, st[2])
    px[22, 5] = st[4]
    px[23, 5] = st[5]
    px[24, 5] = st[4]
    px[22, 6] = st[3]
    px[23, 6] = st[4]
    px[22, 7] = st[2]
    px[23, 7] = st[3]

    # Right wing shaded vertical front face & dark recessed forged inner web
    px[25, 5] = st[2]
    hspan(px, 5, 26, 27, st[1])
    px[28, 5] = st[2]
    px[29, 5] = st[1]
    px[24, 6] = st[2]
    hspan(px, 6, 25, 27, st[1])
    px[28, 6] = st[2]
    px[24, 7] = st[2]
    hspan(px, 7, 25, 26, st[1])
    hspan(px, 7, 27, 28, st[2])
    hspan(px, 8, 22, 23, st[2])
    hspan(px, 8, 24, 25, st[1])
    hspan(px, 8, 26, 27, st[2])
    hspan(px, 9, 22, 24, st[2])
    px[25, 9] = st[1]

    # Right wing steel[0] perimeter outline & dark shoulder crease
    hspan(px, 0, 26, 29, st[0])
    hspan(px, 1, 24, 25, st[0])
    px[23, 2] = st[0]
    px[22, 3] = st[0]
    px[21, 4] = st[0]
    for y in range(1, 6):
        px[30, y] = st[0]
    px[29, 6] = st[0]
    px[29, 7] = st[0]
    px[28, 8] = st[0]
    hspan(px, 9, 26, 27, st[0])
    hspan(px, 10, 21, 25, st[0])
    px[21, 5] = st[1]
    for y in range(6, 10):
        px[21, y] = st[0]

    # 4. Central upright hexagonal nut body (x=10..21, y=4..14)
    # Top hexagonal deck (y=4..9, ~45% of nut height)
    hspan(px, 4, 12, 19, st[0])
    px[11, 5] = st[0]
    px[12, 5] = st[5]
    hspan(px, 5, 13, 14, st[6])
    hspan(px, 5, 15, 16, st[5])
    hspan(px, 5, 17, 19, st[4])
    px[20, 5] = st[0]

    rect_fill(px, 11, 6, 20, 8, st[4])
    px[11, 6] = st[6]
    px[12, 6] = st[5]
    px[11, 7] = st[6]
    px[12, 7] = st[5]
    px[11, 8] = st[5]
    px[12, 8] = st[6]
    px[20, 8] = st[3]

    # Front crown bevel of top hexagonal face (y=9)
    hspan(px, 9, 11, 12, st[5])
    hspan(px, 9, 13, 15, st[6])
    hspan(px, 9, 16, 17, st[5])
    px[18, 9] = st[4]
    hspan(px, 9, 19, 20, st[2])

    # Three distinct vertical hexagonal base facets (y=10..13)
    # Left lit angled facet (x=11..12)
    px[11, 10] = st[5]
    px[12, 10] = st[4]
    px[11, 11] = st[5]
    px[12, 11] = st[4]
    px[12, 12] = st[4]

    # Left-front vertical hex ridge (x=13)
    for y in range(10, 13):
        px[13, y] = st[5]
    px[13, 13] = st[4]

    # Center flat front hex facet (x=14..17)
    px[14, 10] = st[4]
    hspan(px, 10, 15, 17, st[3])
    hspan(px, 11, 14, 16, st[3])
    px[17, 11] = st[2]
    hspan(px, 12, 14, 15, st[3])
    hspan(px, 12, 16, 17, st[2])
    px[14, 13] = st[3]
    hspan(px, 13, 15, 17, st[2])

    # Right-front vertical hex ridge (x=18)
    for y in range(10, 13):
        px[18, y] = st[2]
    px[18, 13] = st[1]

    # Right shaded angled facet (x=19..20)
    px[19, 10] = st[2]
    px[20, 10] = st[1]
    hspan(px, 11, 19, 20, st[1])
    px[19, 12] = st[1]

    # Hexagonal base bottom steel[0] outline
    px[10, 11] = st[0]
    px[11, 12] = st[0]
    px[12, 13] = st[0]
    hspan(px, 14, 13, 18, st[0])
    px[19, 13] = st[0]
    px[20, 12] = st[0]
    px[21, 11] = st[0]

    # 5. Dark elliptical central threaded bore (x=13..18, y=6..8) inside top hex deck
    # Deep kuro[0] void on left/center with two subtle curved internal thread ridges on lit right wall
    px[13, 6] = st[1]
    px[14, 6] = kr[0]
    px[15, 6] = kr[0]
    px[16, 6] = st[0]
    px[17, 6] = st[2]
    px[18, 6] = st[1]

    hspan(px, 7, 13, 16, kr[0])
    px[17, 7] = st[0]
    px[18, 7] = st[1]

    px[13, 8] = st[1]
    px[14, 8] = kr[0]
    px[15, 8] = kr[0]
    px[16, 8] = st[0]
    px[17, 8] = st[2]
    px[18, 8] = st[1]

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-giant-wingnut": ((32, 16), draw_giant_wingnut()),
    }

    for sprite_id, (expected_size, img) in sprites.items():
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()