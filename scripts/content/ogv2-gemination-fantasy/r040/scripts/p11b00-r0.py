import math
import os
import pathlib
import random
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, color)


def draw_lump(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, x0 + dx, y0 + dy, cmap[ch])


def make_tipped_charcoal_sack() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Burlap / ochre ramp
    B0 = PAL["cedar"][0]  # #3b2634 dark burlap outline
    B1 = PAL["cedar"][1]  # #5a3b38 deep underside shadow
    B2 = PAL["cedar"][2]  # #7a543e front dark weave
    B3 = PAL["cedar"][3]  # #9a7048 front mid ochre
    B4 = PAL["cedar"][4]  # #b88e5c top dark weave / mid-light
    B5 = PAL["cedar"][5]  # #d2ac78 top plane ochre base
    B6 = PAL["cedar"][6]  # #e6c898 top-left burlap highlight
    ST = PAL["straw"][4]  # #cabe7c warm straw weave accent

    # Charcoal ramp
    C0 = PAL["kuro"][0]   # #14121f charcoal dark outline & crevices
    C1 = PAL["kuro"][1]   # #201e30 charcoal deep shade
    C2 = PAL["kuro"][2]   # #2f2e42 charcoal front face
    C3 = PAL["kuro"][3]   # #414257 charcoal top facet
    C4 = PAL["kuro"][4]   # #575a6c charcoal lit facet
    C5 = PAL["kuro"][5]   # #727685 sharp charcoal edge glint

    # Soft ground contact shadow (opaque dark ramp shades)
    SH_SACK = PAL["wood"][0]
    SH_COAL = PAL["asphalt"][0]
    fill_rect(img, 3, 14, 18, 14, SH_SACK)
    fill_rect(img, 5, 15, 16, 15, SH_COAL)
    fill_rect(img, 18, 14, 29, 14, SH_COAL)
    fill_rect(img, 20, 15, 28, 15, C0)

    # Left sack bottom seam & corner ears (x=1..3)
    # Upper-left burlap corner ear
    put(img, 2, 2, B0)
    put(img, 1, 3, B0)
    put(img, 2, 3, B5)
    put(img, 1, 4, B0)
    put(img, 2, 4, B4)
    # Pinched bottom seam edge
    for y in range(5, 10):
        put(img, 2, y, B0)
    # Lower-left burlap corner ear
    put(img, 1, 10, B0)
    put(img, 2, 10, B2)
    put(img, 1, 11, B0)
    put(img, 2, 11, B1)
    put(img, 1, 12, B0)
    put(img, 2, 12, B0)

    # Vertical stitched bottom seam at x=3
    put(img, 3, 2, B0)
    for y in range(3, 8):
        put(img, 3, y, B5 if y % 2 == 1 else B3)
    for y in range(8, 13):
        put(img, 3, y, B3 if y % 2 == 0 else B1)
    put(img, 3, 13, B0)

    # Main tipped sack body (x=4..14, y=2..13)
    for x in range(4, 15):
        y_top = 2 if x <= 12 else 3
        put(img, x, y_top, B0)
        put(img, x, 13, B0)

        for y in range(y_top + 1, 13):
            # 3/4 Top plane (y=3..7) with rough woven burlap texture
            if y <= 7:
                if y == 3 and 5 <= x <= 11:
                    col = B6 if x % 2 == 1 else B5
                elif y == 4 and 4 <= x <= 10:
                    col = B6 if (x + y) % 2 == 0 else ST
                else:
                    if (x + y) % 2 == 0:
                        col = B5
                    else:
                        col = B4 if x % 3 != 0 else ST
            # Front shaded face (y=8..12) with rough weave & underside volume
            elif y == 8:
                col = B4 if (x + y) % 2 == 0 else B3
            elif y in (9, 10):
                col = B3 if (x + y) % 2 == 0 else B2
            elif y == 11:
                col = B2 if (x + y) % 2 == 0 else B1
            else:  # y == 12
                col = B1
            put(img, x, y, col)

    # Diagonal slump fold lines & neck cinch shadow before cuff
    for fx, fy, fc in [
        (8, 5, B4), (9, 6, B3), (10, 7, B3), (11, 8, B2),
        (11, 4, B4), (12, 5, B3), (13, 6, B3), (13, 7, B2),
    ]:
        put(img, fx, fy, fc)
    for y in range(4, 13):
        put(img, 14, y, B3 if y <= 6 else (B2 if y <= 9 else B1))

    # Rolled outward burlap cuff & dark hollow sack mouth (x=15..20, y=1..13)
    cuff_map = {
        "0": B0, "1": B1, "2": B2, "3": B3, "4": B4, "5": B5, "6": B6, "S": ST, "K": C0,
    }
    cuff_rows = [
        ".00...",  # y=1
        "0660..",  # y=2
        "650KK0",  # y=3
        "560KK0",  # y=4
        "6S0KK0",  # y=5
        "450KK0",  # y=6
        "540KK0",  # y=7
        "340KK0",  # y=8
        "430KK0",  # y=9
        "230KK0",  # y=10
        "210KK0",  # y=11
        "11100.",  # y=12
        "000...",  # y=13
    ]
    draw_lump(img, 15, 1, cuff_rows, cuff_map)

    # Spilling pile of faceted black charcoal lumps & thick sticks (x=17..30, y=4..14)
    coal_map = {
        "0": C0, "1": C1, "2": C2, "3": C3, "4": C4, "5": C5,
    }

    # Back/upper spilled lump outside sack mouth
    draw_lump(img, 21, 5, [
        ".0000.",
        "045430",
        "022110",
        ".0000.",
    ], coal_map)

    # Upper thick willow charcoal stick/chunk jutting from mouth
    draw_lump(img, 17, 4, [
        ".00000.",
        "0454430",
        "0222110",
        ".00000.",
    ], coal_map)

    # Far-right tumbled charcoal lump on ground
    draw_lump(img, 25, 8, [
        ".0000.",
        "034430",
        "022110",
        ".0000.",
    ], coal_map)

    # Mid-mouth chunky charcoal stick emerging from cavity
    draw_lump(img, 17, 7, [
        "00000.",
        "345430",
        "221110",
        "00000.",
    ], coal_map)

    # Central large faceted charcoal block in spill pile
    draw_lump(img, 20, 8, [
        ".00000.",
        "0454330",
        "0332210",
        "0211110",
        ".00000.",
    ], coal_map)

    # Lower-mouth lump spilling over the bottom cuff lip
    draw_lump(img, 16, 10, [
        ".00000.",
        "0344320",
        "0221110",
        ".00000.",
    ], coal_map)

    # Foreground front-right charcoal chunk
    draw_lump(img, 23, 11, [
        ".0000.",
        "045330",
        "021110",
        ".0000.",
    ], coal_map)

    # Stray small scattered charcoal nugget on far right
    draw_lump(img, 28, 11, [
        ".00",
        "043",
        "021",
        ".00",
    ], coal_map)
    put(img, 30, 12, C0)
    put(img, 30, 13, C0)

    return img


def make_chamomile_poultice_rolls() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Wooden tray ramp
    W0 = PAL["wood"][0]      # #1e1420 dark wood outline
    W1 = PAL["wood"][1]      # #33202a recessed tray interior dark
    W2 = PAL["wood"][2]      # #4a2e2c shaded wood grain / inner wall
    W3 = PAL["wood"][3]      # #633f2e lower front tray wood
    W4 = PAL["wood"][4]      # #7e5536 mid front tray wood
    W5 = PAL["wood"][5]      # #9b6f44 top rim mid-light wood
    W6 = PAL["wood"][6]      # #b88c5c top-left rim highlight
    SH = PAL["darkwood"][0]  # #140c14 ground contact shadow

    # White rolled cloth bandage ramp
    CL0 = PAL["white"][0]    # #6e6a84 cloth dark outline & roll separator
    CL1 = PAL["white"][1]    # #9490a4 spiral swirl line & petal drop shadow
    CL2 = PAL["white"][2]    # #b4b0be cloth inner shade
    CL3 = PAL["white"][3]    # #d0ccd4 right cylinder shade
    CL4 = PAL["white"][4]    # #e4e0e2 soft mid-white cloth
    CL5 = PAL["white"][5]    # #f2eeea lit white cloth
    CL6 = PAL["white"][6]    # #fcfaf4 bright top-left cloth & petal highlight

    # Twine / string ramp
    ST0 = PAL["straw"][1]    # #5f5230 dark twine shadow
    ST1 = PAL["straw"][2]    # #857644 mid twine
    ST2 = PAL["straw"][4]    # #cabe7c lit twine highlight

    # Chamomile flower accents (petals, golden centers, tiny leaf sprigs)
    CR5 = PAL["cream"][5]    # #f2e8c4 shaded warm petal
    CR6 = PAL["cream"][6]    # #faf3dc warm white petal
    YL3 = PAL["yellow"][3]   # #d4ac38 golden flower center shade
    YL4 = PAL["yellow"][4]   # #ecd060 golden flower center mid
    YL5 = PAL["yellow"][5]   # #f8eca0 bright yellow flower highlight
    G1 = PAL["foliage"][1]   # #163428 tiny dark leaf base
    G2 = PAL["foliage"][3]   # #2f6a36 tiny green leaf sprig
    G3 = PAL["foliage"][5]   # #73b83e tiny lit leaf tip

    # 1. Soft contact shadow under wooden tray
    fill_rect(img, 3, 15, 28, 15, SH)
    put(img, 2, 14, SH)
    put(img, 29, 14, SH)

    # 2. Shallow wooden tray back rim, recessed floor, and angled 3/4 side walls
    fill_rect(img, 3, 2, 28, 2, W0)
    for x in range(3, 29):
        put(img, x, 3, W6 if x < 16 else W5)
    fill_rect(img, 3, 4, 28, 10, W1)

    # Left side wall in 3/4 perspective
    for y in range(3, 6):
        put(img, 2, y, W0)
        put(img, 3, y, W6)
    for y in range(6, 11):
        put(img, 1, y, W0)
        put(img, 2, y, W6)
        put(img, 3, y, W2)

    # Right side wall in 3/4 perspective
    for y in range(3, 6):
        put(img, 28, y, W5)
        put(img, 29, y, W0)
    for y in range(6, 11):
        put(img, 28, y, W1)
        put(img, 29, y, W5 if y < 9 else W4)
        put(img, 30, y, W0)

    # 3. Four rolled white cloth bandages tied with string lying inside tray
    roll_specs = [
        (4, 2, 4, True),    # (x0, y_top, y_string, is_leftmost)
        (10, 1, 4, False),
        (16, 1, 5, False),
        (22, 2, 4, False),
    ]

    for x0, y_top, y_str, is_leftmost in roll_specs:
        # Rounded back outline cap of cylinder
        for dx in range(1, 5):
            put(img, x0 + dx, y_top, CL0)

        # Cylindrical cloth barrel (y = y_top + 1 .. 6)
        barrel_shades = [
            CL0 if is_leftmost else CL1,
            CL6,
            CL6,
            CL5,
            CL3,
            CL0,
        ]
        for y in range(y_top + 1, 7):
            for dx in range(6):
                col = barrel_shades[dx]
                if y == y_top + 1 and dx in (3, 4):
                    col = CL6 if dx == 3 else CL4
                put(img, x0 + dx, y, col)

        # Tied hemp string around middle of each bandage roll + small knot
        string_shades = [ST0, ST2, ST2, ST1, ST0, CL0]
        for dx in range(6):
            put(img, x0 + dx, y_str, string_shades[dx])
        put(img, x0 + 2, y_str + 1, ST1)
        put(img, x0 + 3, y_str + 1, ST0)

        # Forward-facing spiral cloth end (y = 7..10)
        spiral_map = {
            "0": CL0, "1": CL1, "2": CL2, "3": CL3, "4": CL4, "5": CL5, "6": CL6,
        }
        left_edge_7 = "0" if is_leftmost else "1"
        left_edge_8 = "0" if is_leftmost else "2"
        spiral_rows = [
            f"{left_edge_7}66530",  # y=7 top ridge of spiral cut face
            f"{left_edge_8}61250",  # y=8 inner dark spiral center
            f"{left_edge_7}54130",  # y=9 spiral coil wrapping around
            "033210",               # y=10 base tucked behind front tray lip
        ]
        draw_lump(img, x0, 7, spiral_rows, spiral_map)

    # 4. Front wooden tray wall (y = 11..14) overlapping lower roll bases
    put(img, 1, 11, W0)
    for x in range(2, 30):
        put(img, x, 11, W6 if x < 15 else (W5 if x < 25 else W4))
    put(img, 30, 11, W0)

    # Upper front wood face with subtle plank grain (y = 12)
    put(img, 1, 12, W0)
    for x in range(2, 30):
        if x in (6, 7, 8):
            col = W5
        elif x >= 23 or x in (16, 17, 18):
            col = W3
        else:
            col = W4
        put(img, x, 12, col)
    put(img, 30, 12, W0)

    # Lower shaded front wood face (y = 13)
    put(img, 1, 13, W0)
    for x in range(2, 30):
        col = W3 if (x < 20 and x not in (10, 11, 12)) else W2
        put(img, x, 13, col)
    put(img, 30, 13, W0)

    # Bottom wood outline (y = 14)
    fill_rect(img, 2, 14, 29, 14, W0)

    # 5. Small white-and-yellow chamomile flowers scattered on top (no green dome)
    # Flower 1 (left-center valley at x=9, y=5)
    put(img, 8, 6, G2)
    put(img, 7, 6, G1)
    put(img, 9, 3, CL1)
    put(img, 9, 4, CL6)
    put(img, 8, 5, CL6)
    put(img, 10, 5, CR6)
    put(img, 9, 6, CR6)
    put(img, 10, 6, CL1)
    put(img, 9, 5, YL4)

    # Flower 2 (hero blossom in center valley at x=15..16, y=3)
    put(img, 13, 3, G1)
    put(img, 14, 4, G2)
    put(img, 17, 2, G3)
    put(img, 15, 1, CL1)
    put(img, 16, 1, CL1)
    put(img, 15, 2, CL6)
    put(img, 16, 2, CR6)
    put(img, 14, 3, CL6)
    put(img, 17, 3, CR6)
    put(img, 15, 4, CR6)
    put(img, 16, 4, CR5)
    put(img, 17, 4, CL1)
    put(img, 15, 3, YL5)
    put(img, 16, 3, YL3)

    # Flower 3 (right-center valley at x=22, y=5)
    put(img, 23, 6, G2)
    put(img, 24, 6, G1)
    put(img, 22, 3, CL1)
    put(img, 22, 4, CL6)
    put(img, 21, 5, CL6)
    put(img, 23, 5, CR6)
    put(img, 22, 6, CR6)
    put(img, 21, 6, CL1)
    put(img, 22, 5, YL4)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tipped-charcoal-sack", (32, 16), make_tipped_charcoal_sack()),
        ("fa-chamomile-poultice-rolls", (32, 16), make_chamomile_poultice_rolls()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()