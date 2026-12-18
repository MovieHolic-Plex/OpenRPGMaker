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


def hex_to_rgba(hex_code: str) -> tuple[int, int, int, int]:
    h = hex_code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgb() -> set[tuple[int, int, int]]:
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            r, g, b, _ = hex_to_rgba(h)
            allowed.add((r, g, b))
    return allowed


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], allowed_rgb: set[tuple[int, int, int]]) -> None:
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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_cup_socket(img: Image.Image, x0: int, catchlight_rgba: tuple[int, int, int, int]) -> None:
    steel = [hex_to_rgba(c) for c in PALETTE["steel"]]

    # foreshortened 6x3 concave cup socket at y = 3..5:
    # top-left inner wall is in shadow; bottom-right inner bowl catches top-left light
    top_row = [steel[1], steel[0], steel[0], steel[1]]
    for i, col in enumerate(top_row):
        img.putpixel((x0 + 1 + i, 3), col)

    mid_row = [steel[0], steel[1], steel[2], steel[3], steel[4], steel[2]]
    for i, col in enumerate(mid_row):
        img.putpixel((x0 + i, 4), col)

    bot_row = [steel[1], steel[2], steel[3], steel[4]]
    for i, col in enumerate(bot_row):
        img.putpixel((x0 + 1 + i, 5), col)

    # rim specular catchlight on bottom-right lip outside the depression
    img.putpixel((x0 + 5, 5), catchlight_rgba)


def draw_dwarven_rivet_heading_block() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    steel = [hex_to_rgba(c) for c in PALETTE["steel"]]
    kuro = [hex_to_rgba(c) for c in PALETTE["kuro"]]
    asphalt = [hex_to_rgba(c) for c in PALETTE["asphalt"]]

    # 1. Soft opaque contact shadow on the floor (shifted slightly right for top-left light)
    draw.line([(1, 15), (31, 15)], fill=asphalt[2])
    draw.line([(4, 15), (29, 15)], fill=asphalt[1])
    img.putpixel((0, 14), asphalt[2])
    img.putpixel((31, 14), asphalt[2])

    # 2. Squat trapezoidal silhouette bounds (uniform 3-row steps from narrower top to wider flat base)
    row_bounds = {
        1: (5, 26),
        2: (4, 27),
        3: (4, 27),
        4: (4, 27),
        5: (3, 28),
        6: (3, 28),
        7: (3, 28),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (1, 30),
        12: (1, 30),
        13: (1, 30),
        14: (1, 30),
    }

    # Top back outline & flat bottom base outline in darkest steel ramp shade
    draw.line([(5, 1), (26, 1)], fill=steel[0])
    draw.line([(1, 14), (30, 14)], fill=steel[0])

    # Left & right outer outlines
    for y in range(2, 14):
        xl, xr = row_bounds[y]
        img.putpixel((xl, y), steel[0])
        img.putpixel((xr, y), steel[0])

    # 3. Polished top plane (y = 2..6, ~38% of block height)
    # Back polished rim (y = 2)
    draw.line([(5, 2), (11, 2)], fill=steel[6])
    draw.line([(12, 2), (20, 2)], fill=steel[5])
    draw.line([(21, 2), (25, 2)], fill=steel[4])
    img.putpixel((26, 2), steel[3])

    # Polished top field (y = 3..5)
    for y in (3, 4, 5):
        draw.line([(5, y), (18, y)], fill=steel[5])
        draw.line([(19, y), (25, y)], fill=steel[4])
        img.putpixel((26, y), steel[3])
        if y in (3, 4):
            img.putpixel((5, y), steel[6])

    # Sloping outer side cheeks beginning to flare at y = 5..6
    img.putpixel((4, 5), steel[5])
    img.putpixel((27, 5), steel[2])

    # Front-top polished bevel ridge (y = 6) separating top plane from front face
    img.putpixel((4, 6), steel[5])
    draw.line([(5, 6), (17, 6)], fill=steel[6])
    img.putpixel((11, 6), steel[5])  # subtle wear break in specular edge
    draw.line([(18, 6), (24, 6)], fill=steel[5])
    draw.line([(25, 6), (26, 6)], fill=steel[4])
    img.putpixel((27, 6), steel[2])

    # 4. Three large cup-shaped sockets across the polished top (each 6x3 at x0 = 6, 13, 20)
    draw_cup_socket(img, 6, steel[6])
    draw_cup_socket(img, 13, steel[6])
    draw_cup_socket(img, 20, steel[5])
    # Specular highlights on the polished bridges between sockets
    img.putpixel((12, 4), steel[6])
    img.putpixel((19, 4), steel[5])

    # 5. Front trapezoidal forged-iron face & sloping side bevels (y = 7..13)
    for y in range(7, 14):
        xl, xr = row_bounds[y]
        # Left sloping cheek catches top-left key light
        if y <= 8:
            left_cheek = steel[5]
        elif y <= 11:
            left_cheek = steel[4]
        else:
            left_cheek = steel[3]
        img.putpixel((xl + 1, y), left_cheek)

        # Right sloping cheek faces away from light
        img.putpixel((xr - 1, y), steel[1])

        # Front face interior with top-left to bottom-right forged shading
        for x in range(xl + 2, xr - 1):
            if y == 13:
                col = steel[2] if x <= 8 else steel[1]
            else:
                diag = x + (y - 7) * 2
                if diag <= 16:
                    col = steel[3]
                elif diag <= 30:
                    col = steel[2]
                else:
                    col = steel[1]
            img.putpixel((x, y), col)

    # Subtle forged hammer facets on front iron cheeks
    img.putpixel((6, 8), steel[4])
    img.putpixel((7, 9), steel[2])
    img.putpixel((24, 9), steel[1])
    img.putpixel((25, 10), steel[3])

    # 6. Deep rectangular handhold in the center of the front face (x = 11..20, y = 9..11)
    # Upper recessed chamfer lip above the opening
    draw.line([(11, 8), (15, 8)], fill=steel[2])
    draw.line([(16, 8), (20, 8)], fill=steel[1])

    # Left & right vertical jambs (right jamb faces left toward light)
    draw.line([(10, 9), (10, 11)], fill=steel[2])
    draw.line([(21, 9), (21, 11)], fill=steel[3])

    # Deep cavity interior: dark overhanging roof/left shadow + dimly lit inner shelf & right wall
    draw.rectangle([11, 9, 20, 11], fill=steel[0])
    draw.line([(11, 9), (19, 9)], fill=kuro[0])
    draw.line([(11, 10), (14, 10)], fill=kuro[0])
    img.putpixel((20, 10), steel[1])
    draw.line([(11, 11), (12, 11)], fill=kuro[0])
    draw.line([(16, 11), (19, 11)], fill=steel[1])
    img.putpixel((20, 11), steel[2])

    # Bright upward-facing bottom grip sill lip (y = 12)
    img.putpixel((11, 12), steel[3])
    draw.line([(12, 12), (17, 12)], fill=steel[5])
    draw.line([(18, 12), (20, 12)], fill=steel[4])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    allowed_rgb = build_allowed_rgb()

    sprite_id = "fa-dwarven-rivet-heading-block"
    sprite = draw_dwarven_rivet_heading_block()
    validate_sprite(sprite, (32, 16), allowed_rgb)
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()