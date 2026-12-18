import os
import sys
from PIL import Image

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


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PAL.values()
    for rgba in colors
}


def put(px, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def draw_chair() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    red = PAL["red"]
    kuro = PAL["kuro"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadows under all four straight legs
    # Back-left leg shadow (foot ends at y=24, x=11..13)
    for x in (11, 12, 13):
        put(px, x, 25, shd[0])
    put(px, 14, 25, shd[1])
    put(px, 14, 24, shd[1])

    # Back-right leg shadow (foot ends at y=26, x=23..26)
    for x in (24, 25, 26):
        put(px, x, 27, shd[0])
    put(px, 23, 27, shd[1])
    put(px, 27, 27, shd[1])
    put(px, 27, 26, shd[1])

    # Front-left leg shadow (foot ends at y=27, x=4..7)
    for x in (5, 6, 7):
        put(px, x, 28, shd[0])
    put(px, 4, 28, shd[1])
    put(px, 8, 28, shd[1])
    put(px, 8, 27, shd[1])

    # Front-right leg shadow (foot ends at y=29, x=16..19)
    for x in (17, 18, 19):
        put(px, x, 30, shd[0])
    put(px, 16, 30, shd[1])
    put(px, 20, 30, shd[1])
    put(px, 20, 29, shd[1])

    # 2. Four straight wooden legs
    # Back-left leg (x=11..13, visible below front apron down to y=24)
    for y in range(18, 25):
        put(px, 11, y, wood[0])
        put(px, 13, y, wood[0])
        if y == 24:
            put(px, 12, y, wood[0])
        elif y <= 21:
            put(px, 12, y, wood[1])
        else:
            put(px, 12, y, wood[2])

    # Back-right leg (x=23..26, extends straight down to y=26)
    for y in range(14, 27):
        put(px, 23, y, wood[0])
        put(px, 26, y, wood[0])
        if y == 26:
            put(px, 24, y, wood[0])
            put(px, 25, y, wood[0])
        elif y <= 17:
            put(px, 24, y, wood[2])
            put(px, 25, y, wood[1])
        else:
            put(px, 24, y, wood[3])
            put(px, 25, y, wood[1])

    # Front-left leg (x=4..7, extends straight down to y=27)
    for y in range(17, 28):
        put(px, 4, y, wood[0])
        put(px, 7, y, wood[0])
        if y == 27:
            put(px, 5, y, wood[0])
            put(px, 6, y, wood[0])
        elif y <= 19:
            put(px, 5, y, wood[4])
            put(px, 6, y, wood[3])
        elif y == 20:
            put(px, 5, y, wood[3])
            put(px, 6, y, wood[2])
        elif y <= 24:
            put(px, 5, y, wood[5])
            put(px, 6, y, wood[3])
        else:
            put(px, 5, y, wood[4])
            put(px, 6, y, wood[2])

    # Front-right leg (x=16..19, extends straight down to y=29)
    for y in range(19, 30):
        put(px, 16, y, wood[0])
        put(px, 19, y, wood[0])
        if y == 29:
            put(px, 17, y, wood[0])
            put(px, 18, y, wood[0])
        elif y <= 21:
            put(px, 17, y, wood[3])
            put(px, 18, y, wood[2])
        elif y == 22:
            put(px, 17, y, wood[3])
            put(px, 18, y, wood[1])
        elif y <= 26:
            put(px, 17, y, wood[4])
            put(px, 18, y, wood[2])
        else:
            put(px, 17, y, wood[3])
            put(px, 18, y, wood[2])

    # 3. Wooden seat frame / apron connecting the four straight legs
    # Front wooden apron rail between front-left and front-right legs
    for x in range(4, 20):
        if x <= 7:
            fy = 18
        elif x <= 14:
            fy = 19
        else:
            fy = 20

        if x == 4:
            put(px, x, fy, wood[0])
            put(px, x, fy + 1, wood[0])
        elif x in (5, 6):
            put(px, x, fy, wood[4] if x == 5 else wood[3])
        elif x == 7:
            put(px, x, fy, wood[4])
            put(px, x, fy + 1, wood[0])
        elif x <= 15:
            put(px, x, fy, wood[4] if x <= 11 else wood[3])
            put(px, x, fy + 1, wood[0])
        elif x == 16:
            put(px, x, fy, wood[3])
            put(px, x, fy + 1, wood[0])
        elif x in (17, 18):
            put(px, x, fy, wood[3] if x == 17 else wood[2])
        elif x == 19:
            put(px, x, fy, wood[1])
            put(px, x, fy + 1, wood[0])

    # Right-side wooden apron rail receding from front-right (x=19) to back-right (x=26)
    right_apron_y = {20: 19, 21: 18, 22: 18, 23: 17, 24: 16}
    for x, ay in right_apron_y.items():
        shade = wood[2] if x <= 21 else wood[1]
        put(px, x, ay, shade)
        if x <= 23:
            put(px, x, ay + 1, wood[0])

    # 4. Flat wooden board backrest (3/4 angle with visible top plane & right thickness)
    # Left outline (x=11)
    for y in range(1, 12):
        put(px, 11, y, wood[0])

    # Top outline, lit top thickness plane, and wooden front face (x=12..24)
    for x in range(12, 25):
        top_out = 0 if x <= 19 else 1
        top_plane = top_out + 1
        put(px, x, top_out, wood[0])
        put(px, x, top_plane, wood[6] if x <= 21 else wood[5])

        for y in range(top_plane + 1, 13):
            if y == top_plane + 1 and x <= 16:
                c = wood[6] if x <= 13 else wood[5]
            elif x <= 15 and y <= 6:
                c = wood[5]
            elif x >= 22 or y >= 11:
                c = wood[3]
            else:
                c = wood[4]
            put(px, x, y, c)

    # Subtle vertical wood grain streaks on the flat backrest board
    for y in (4, 5, 6, 7):
        put(px, 13, y, wood[5])
    for y in (7, 8, 9, 10):
        put(px, 14, y, wood[3])
    for y in (5, 6, 7, 8, 9):
        put(px, 23, y, wood[3])
    for y in (8, 9, 10, 11):
        put(px, 24, y, wood[2])

    # Right-side 3D thickness of the flat backrest board (x=25..26)
    put(px, 25, 1, wood[0])
    for y in range(2, 15):
        put(px, 25, y, wood[2] if y <= 5 else wood[1])
        put(px, 26, y, wood[0])

    # One black spade shape cut out in the center of the flat board backrest (x=15..21, y=3..10)
    spade_rows = {
        3: [18],
        4: [17, 18, 19],
        5: [16, 17, 18, 19, 20],
        6: [15, 16, 17, 18, 19, 20, 21],
        7: [15, 16, 17, 18, 19, 20, 21],
        8: [15, 16, 18, 20, 21],
        9: [18],
        10: [17, 18, 19],
    }
    for y, xs in spade_rows.items():
        for x in xs:
            put(px, x, y, kuro[0])

    # Inner cutout thickness shading & lit bottom-right wood rim highlights
    put(px, 16, 5, kuro[1])
    put(px, 15, 6, kuro[1])
    put(px, 17, 8, wood[5])
    put(px, 19, 8, wood[5])
    put(px, 19, 9, wood[5])
    put(px, 20, 10, wood[5])
    put(px, 18, 11, wood[5])

    # 5. Plush red seat cushion (large 3/4 top plane + front & right vertical sides)
    left_top = {4: 16, 5: 15, 6: 14, 7: 14, 8: 13, 9: 12, 10: 12}
    for x in range(4, 26):
        if x == 4:
            put(px, 4, 16, red[0])
            put(px, 4, 17, red[0])
        elif x <= 10:
            ty = left_top[x]
            by = 17 if x <= 7 else 18
            fy = by - 1
            put(px, x, ty, red[0])
            for y in range(ty + 1, fy):
                put(px, x, y, red[4])
            if fy > ty:
                put(px, x, fy, red[2] if x >= 6 else red[3])
            put(px, x, by, red[0])
        elif x <= 19:
            ty = 11 if x <= 14 else 12
            by = 18 if x <= 14 else 19
            fy = by - 1
            ridge = fy - 1
            put(px, x, ty, red[0])
            for y in range(ty + 1, ridge):
                if x <= 15 and y <= ty + 2:
                    put(px, x, y, red[4])
                elif y == ty + 1 and x >= 17:
                    put(px, x, y, red[2])
                else:
                    put(px, x, y, red[3])
            put(px, x, ridge, red[4] if x <= 15 else red[3])
            put(px, x, fy, red[2] if x <= 17 else red[1])
            put(px, x, by, red[0])
        elif x <= 24:
            ty = 12 if x <= 21 else 13
            by_map = {20: 18, 21: 17, 22: 17, 23: 16, 24: 15}
            by = by_map[x]
            side_y = by - 1
            put(px, x, ty, red[0])
            for y in range(ty + 1, side_y):
                put(px, x, y, red[3] if x <= 21 else red[2])
            if side_y > ty:
                put(px, x, side_y, red[1])
            put(px, x, by, red[0])
        elif x == 25:
            put(px, 25, 13, red[0])
            put(px, 25, 14, red[0])

    # Top-left specular highlight and subtle cushion button-tuft detail on red top plane
    put(px, 10, 13, red[5])
    put(px, 11, 13, red[5])
    put(px, 12, 13, red[5])
    put(px, 9, 14, red[5])

    # Upholstered center tuft dimple
    put(px, 14, 15, red[2])
    put(px, 15, 15, red[4])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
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

    sprite = draw_chair()
    validate_sprite(sprite, (32, 32))

    out_path = os.path.join(out_dir, "fa-cutlass-leg-card-chair.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()