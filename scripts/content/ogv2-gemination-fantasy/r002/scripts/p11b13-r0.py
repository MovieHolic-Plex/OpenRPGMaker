import os
import sys
from PIL import Image

PALETTE = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": [
        "#3a3452",
        "#544c68",
        "#706a80",
        "#908a94",
        "#b0aaa6",
        "#cdc8ba",
        "#e6e2d0",
    ],
    "pavement": [
        "#2a2640",
        "#403a56",
        "#5a546c",
        "#767084",
        "#948e98",
        "#b2aca8",
        "#cec8bc",
    ],
    "asphalt": [
        "#1c1a2c",
        "#2a2838",
        "#3a3848",
        "#4c4a5a",
        "#615f6e",
        "#787684",
    ],
    "steel": [
        "#1c1c2c",
        "#30303f",
        "#484a58",
        "#646874",
        "#848a92",
        "#a8aeb0",
        "#cdd2d0",
    ],
    "tile": [
        "#1e2440",
        "#2c3858",
        "#3e5070",
        "#546a88",
        "#7088a0",
        "#92a8b8",
        "#b8c8d0",
    ],
    "glass": [
        "#0e1630",
        "#162a4a",
        "#224868",
        "#346a86",
        "#5490a8",
        "#86b8c8",
        "#c4e0e4",
    ],
    "white": [
        "#6e6a84",
        "#9490a4",
        "#b4b0be",
        "#d0ccd4",
        "#e4e0e2",
        "#f2eeea",
        "#fcfaf4",
    ],
    "coolwhite": [
        "#5c6480",
        "#8088a0",
        "#a4acbe",
        "#c4cad6",
        "#dde2e8",
        "#eef2f2",
    ],
    "cream": [
        "#5e4f5c",
        "#857466",
        "#ab9a78",
        "#cdbd92",
        "#e4d6a8",
        "#f2e8c4",
        "#faf3dc",
    ],
    "kinari": [
        "#6e5a6a",
        "#94808a",
        "#b8a49e",
        "#d6c4b4",
        "#ecd6c6",
        "#f6ead8",
    ],
    "stone": [
        "#2b203f",
        "#4a3a52",
        "#6d6363",
        "#928484",
        "#aa9a94",
        "#c4b8ac",
        "#dcd4c4",
    ],
    "flagstone": [
        "#2a2a30",
        "#44443e",
        "#605f52",
        "#7e7c68",
        "#9c9a82",
        "#bab8a0",
    ],
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
    ],
    "cedar": [
        "#3b2634",
        "#5a3b38",
        "#7a543e",
        "#9a7048",
        "#b88e5c",
        "#d2ac78",
        "#e6c898",
    ],
    "darkwood": [
        "#140c14",
        "#22141c",
        "#331e22",
        "#462a28",
        "#5c3a30",
        "#744e3c",
    ],
    "floorwood": [
        "#3c1e24",
        "#5c3020",
        "#804818",
        "#a4662c",
        "#c48a48",
        "#dcb070",
    ],
    "rooftile": [
        "#2b203f",
        "#562945",
        "#7a3440",
        "#a04a38",
        "#c67832",
        "#e0a04c",
        "#ecdb95",
    ],
    "brick": [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#a8503e",
        "#c47452",
        "#dc9c74",
    ],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": [
        "#4a2028",
        "#783420",
        "#a85420",
        "#d07a2c",
        "#e8a448",
        "#f6cc7c",
    ],
    "yellow": [
        "#4a3020",
        "#7a5420",
        "#aa8024",
        "#d4ac38",
        "#ecd060",
        "#f8eca0",
    ],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": [
        "#2a2838",
        "#3a3848",
        "#434151",
        "#4c4a5a",
        "#565464",
        "#615f6e",
    ],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": [
        "#1b1a33",
        "#2a2c4a",
        "#3b4263",
        "#51597c",
        "#6a7592",
        "#8a94a8",
        "#adb3ba",
        "#d2d2cc",
    ],
    "ibushi": [
        "#1f1c2e",
        "#302e42",
        "#464558",
        "#5f5f70",
        "#7c7d88",
        "#9c9ca0",
        "#bdbcb6",
        "#dcd9cc",
    ],
    "kuro": [
        "#14121f",
        "#201e30",
        "#2f2e42",
        "#414257",
        "#575a6c",
        "#727685",
        "#949aa2",
        "#b9bdbc",
    ],
    "cha": [
        "#24142a",
        "#3d1f30",
        "#5a2e33",
        "#77423a",
        "#95593f",
        "#b47a4c",
        "#d0a068",
        "#e8c890",
    ],
    "midori": [
        "#12222c",
        "#1c3638",
        "#2a4e48",
        "#3d6a5a",
        "#588868",
        "#7ea67e",
        "#a8c49a",
        "#d0dcb8",
    ],
    "aka": [
        "#2b1430",
        "#4a1c34",
        "#6e2a36",
        "#8e3c38",
        "#ac5640",
        "#c87850",
        "#e0a070",
        "#f0cc9c",
    ],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_COLORS = set()
RAMP = {}
for r_name, hex_list in PALETTE.items():
    RAMP[r_name] = [hex_to_rgba(h) for h in hex_list]
    for c in RAMP[r_name]:
        ALLOWED_COLORS.add(c[:3])


def draw_soap_bricks():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    # Palette shorthands
    M = RAMP["midori"]  # Pale green soap (8 shades: 0..7)
    C = RAMP["cream"]  # Cream soap (7 shades: 0..6)
    K = RAMP["kinari"]  # Waxed linen square (6 shades: 0..5)
    S = RAMP["stone"]  # Contact shadow (7 shades: 0..6)
    F = RAMP["foliage"]  # Pressed leaf detail (7 shades: 0..6)

    # 1. Soft contact shadow beneath the waxed linen square (y=13..15)
    for x in range(2, 15):
        px[x, 15] = S[0]
    px[1, 14] = S[0]
    px[15, 14] = S[0]

    # 2. Flat waxed linen mat (y=9..14, x=1..14)
    for y in range(9, 15):
        for x in range(1, 15):
            if y == 9 or y == 14 or x == 1 or x == 14:
                px[x, y] = K[0]  # Darkest kinari outline
            elif y == 13 or x == 13:
                px[x, y] = K[2]  # Right/bottom shaded fold
            elif y == 10 and x < 12:
                px[x, y] = K[4]  # Top-left lit linen surface
            else:
                px[x, y] = K[3]  # Mid-tone waxed linen

    # Trim corners of the linen mat so it sits cleanly in 3/4 view
    px[1, 9] = (0, 0, 0, 0)
    px[14, 9] = (0, 0, 0, 0)
    px[2, 9] = K[0]
    px[13, 9] = K[0]
    px[1, 10] = K[0]
    px[14, 10] = K[0]

    # Cast shadow of the bricks onto the right/bottom of the linen mat
    for x in range(3, 14):
        px[x, 13] = K[1]
    px[13, 11] = K[1]
    px[13, 12] = K[1]

    # 3. Bottom Brick (Back/Base tier): Pale Green Soap (Midori)
    # Spans x=2..11, y=5..10 (wide rectangular block)
    # Top face: y=5..7, Front face: y=8..10
    for x in range(2, 12):
        px[x, 4] = M[1]  # Top edge outline
        px[x, 10] = M[0]  # Bottom edge outline
    for y in range(5, 10):
        px[1, y] = M[1] if y < 7 else M[0]  # Left outline
        px[12, y] = M[0]  # Right outline

    # Top face of Bottom Green Brick (y=5..6)
    for x in range(2, 12):
        px[x, 5] = M[7] if x < 9 else M[6]
        px[x, 6] = M[6] if x < 10 else M[5]
    # Front face of Bottom Green Brick (y=7..9)
    for x in range(2, 12):
        px[x, 7] = M[6]  # Bright ridge highlight between top & front face
        px[x, 8] = M[5] if x < 10 else M[4]
        px[x, 9] = M[4] if x < 10 else M[3]

    # 4. Middle Stepped Brick (Offset up-left, stacked on top of base brick): Cream Soap
    # Spans x=2..9, y=2..6
    # Top face: y=2..3, Front face: y=4..5, Bottom outline: y=6
    for x in range(2, 10):
        px[x, 1] = C[1]  # Top outline
        px[x, 6] = C[0]  # Bottom outline resting on green brick
    for y in range(2, 6):
        px[1, y] = C[1] if y < 4 else C[0]  # Left outline
        px[10, y] = C[0]  # Right outline

    # Top face of Cream Brick (y=2..3)
    for x in range(2, 10):
        px[x, 2] = C[6] if x < 8 else C[5]
        px[x, 3] = C[5] if x < 8 else C[4]
    # Front face of Cream Brick (y=4..5)
    for x in range(2, 10):
        px[x, 4] = C[4] if x < 8 else C[3]
        px[x, 5] = C[3] if x < 8 else C[2]

    # Curled soap shaving resting on top of the cream brick (x=4..7, y=0..2)
    px[4, 1] = C[6]
    px[5, 1] = C[6]
    px[6, 1] = C[5]
    px[6, 2] = C[2]  # Inner shadow of curl
    px[5, 2] = C[6]  # Rolled highlight

    # 5. Front Stepped Brick (Lower-right foreground step on the linen): Pale Green Soap
    # Spans x=4..12, y=7..12
    # Top face: y=7..8, Front face: y=9..11, Bottom outline: y=12
    for x in range(4, 13):
        px[x, 6] = M[1]  # Top border separating from upper bricks
        px[x, 12] = M[0]  # Bottom border on linen
    for y in range(7, 12):
        px[3, y] = M[1] if y < 9 else M[0]  # Left border
        px[13, y] = M[0]  # Right border

    # Top face of Front Green Brick (y=7..8)
    for x in range(4, 13):
        px[x, 7] = M[7] if x < 10 else M[6]
        px[x, 8] = M[6] if x < 11 else M[5]

    # Front face of Front Green Brick (y=9..11) in two clear shades
    for x in range(4, 13):
        px[x, 9] = M[5] if x < 11 else M[4]
        px[x, 10] = M[4] if x < 11 else M[3]
        px[x, 11] = M[3] if x < 11 else M[2]

    # 6. Pressed leaf motif centered on the front face of the front bar (x=6..10, y=9..11)
    px[7, 9] = F[3]
    px[8, 9] = F[4]
    px[9, 9] = F[2]
    px[6, 10] = F[2]  # Stem left
    px[7, 10] = F[4]  # Leaf body
    px[8, 10] = F[3]  # Leaf center vein
    px[9, 10] = F[2]  # Leaf tip
    px[7, 11] = F[2]  # Lower leaf lobe
    px[8, 11] = F[1]

    return img


def verify_and_save(img, out_dir, sprite_id):
    if img.size != (16, 16):
        raise ValueError(f"Sprite {sprite_id} is not 16x16: {img.size}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_COLORS:
                raise ValueError(
                    f"Color {(r, g, b)} at ({x},{y}) not in palette"
                )
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, "PNG")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError(
            "Output directory must be provided as sys.argv[1]"
        )
    out_dir = sys.argv[1]
    img = draw_soap_bricks()
    verify_and_save(img, out_dir, "fa-soap-bricks")


if __name__ == "__main__":
    main()