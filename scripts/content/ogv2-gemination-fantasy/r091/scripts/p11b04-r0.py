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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


RAMP = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {rgb for cols in RAMP.values() for rgb in cols}


def put_px(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def draw_rows(
    img: Image.Image,
    y_start: int,
    rows: list[tuple[int, list[tuple[int, int, int] | None]]],
) -> None:
    for dy, (x_start, cols) in enumerate(rows):
        y = y_start + dy
        for dx, col in enumerate(cols):
            if col is not None:
                put_px(img, x_start + dx, y, col)


def draw_hound_leash_basket() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    ink = RAMP["ink"]
    pave = RAMP["pavement"]
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    fw = RAMP["floorwood"]
    cha = RAMP["cha"]
    maple = RAMP["maple"]
    red = RAMP["red"]
    yel = RAMP["yellow"]

    # 1. Ground contact shadows (opaque dark ramp shades only)
    for y in range(21, 30):
        for x in range(4, 29):
            d_basket = math.hypot((x - 16.2) / 11.4, (y - 24.8) / 3.0)
            d_clip = math.hypot((x - 7.4) / 3.1, (y - 28.0) / 1.5)
            d = min(d_basket, d_clip)
            if d <= 0.78:
                put_px(img, x, y, ink[0])
            elif d <= 1.0:
                put_px(img, x, y, pave[0])

    # Geometry sets for the round woven wicker basket
    body_spans = {
        10: (3, 28),
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (3, 28),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (6, 25),
        23: (7, 24),
        24: (8, 23),
        25: (10, 21),
        26: (12, 19),
    }
    body_set = {
        (x, y)
        for y, (xl, xr) in body_spans.items()
        for x in range(xl, xr + 1)
    }

    rim_outer = set()
    rim_inner = set()
    for y in range(3, 15):
        for x in range(1, 31):
            if ((x - 15.5) / 13.5) ** 2 + ((y - 8.7) / 4.9) ** 2 <= 1.0:
                rim_outer.add((x, y))
            if ((x - 15.5) / 10.6) ** 2 + ((y - 8.9) / 2.7) ** 2 <= 1.0:
                rim_inner.add((x, y))
    rim_ring = rim_outer - rim_inner
    whole_basket = body_set | rim_outer

    rim_bottom_y: dict[int, int] = {}
    for x in range(2, 30):
        ys = [y for (rx, y) in rim_outer if rx == x]
        if ys:
            rim_bottom_y[x] = max(ys)

    def is_body_outline(x: int, y: int) -> bool:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1)):
            if (nx, ny) not in whole_basket:
                return True
        return False

    # 2. Woven wicker front wall & cylindrical shading
    for y in range(10, 27):
        xl, xr = body_spans[y]
        for x in range(xl, xr + 1):
            if (x, y) in rim_outer:
                continue
            if is_body_outline(x, y):
                put_px(img, x, y, cedar[0])
                continue

            nx = (x - 15.5) / 11.5
            if nx < -0.68:
                base = 3
            elif nx < -0.12:
                base = 4
            elif nx < 0.36:
                base = 3
            elif nx < 0.72:
                base = 2
            else:
                base = 1

            rby = rim_bottom_y.get(x, 10)
            dy = y - rby

            if dy == 1:
                # Crisp cast shadow directly beneath rolled wicker rim
                shade = max(1, base - 2)
            elif is_body_outline(x, y + 1):
                # Braided foot-ring just above bottom outline
                shade = max(1, base - 1 + ((x + 1) % 2 if nx < 0.25 else 0))
            else:
                course = (dy - 2) // 2
                v = (dy - 2) % 2
                h = (x + (course % 2) * 2) % 4
                if h == 0:
                    # Vertical warp reed stake
                    shade = max(1, base - (2 if v == 1 else 1))
                elif h == 1:
                    # Lit left swell of horizontal wicker reed
                    if v == 0:
                        boost = 2 if (-0.52 <= nx <= -0.18 and 2 <= dy <= 5) else 1
                        shade = min(6, base + boost)
                    else:
                        shade = base
                elif h == 2:
                    shade = base if v == 0 else max(1, base - 1)
                else:
                    shade = max(1, base - 1)

            put_px(img, x, y, cedar[shade])

    # 3. Back rim & dark basket interior cavity
    for (x, y) in sorted(rim_inner):
        # Subtle top-left cast shadow inside deep basket recess
        if x < 16 and y < 9:
            put_px(img, x, y, wood[0])
        elif x > 21 and y >= 9:
            put_px(img, x, y, cedar[0])
        else:
            put_px(img, x, y, wood[1])

    def shade_rim_pixel(x: int, y: int, is_front: bool) -> tuple[int, int, int]:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in whole_basket:
                return cedar[0]
        if is_front and (x, y - 1) in rim_inner:
            return cedar[1] if x < 13 else cedar[0]
        if is_front and (x, y + 1) in body_set and (x, y + 1) not in rim_outer:
            return cedar[1] if x < 20 else cedar[0]
        if not is_front and (x, y + 1) in rim_inner:
            return cedar[1] if x < 16 else cedar[2]

        twist = (x + y * 2) % 3
        if x <= 13 and y <= 11:
            return cedar[6 if twist == 0 else (5 if twist == 1 else 4)]
        if x <= 20:
            return cedar[5 if twist == 0 else (4 if twist == 1 else 3)]
        return cedar[4 if twist == 0 else (3 if twist == 1 else 2)]

    for (x, y) in sorted(rim_ring):
        if y <= 8:
            put_px(img, x, y, shade_rim_pixel(x, y, is_front=False))

    # 4. Three coiled leather dog leashes with brass clips (asymmetric cluster)
    # Coil 1: Back-left warm saddle-tan leather coil (floorwood)
    F0, F1, F2, F3, F4, F5 = fw[0], fw[1], fw[2], fw[3], fw[4], fw[5]
    coil1_rows = [
        (8, [F0, F4, F5, F5, F4, F0]),
        (7, [F0, F4, F5, F2, F0, F1, F3, F0]),
        (6, [F0, F4, F3, F0, F4, F5, F3, F1, F2, F0]),
        (7, [F0, F2, F3, F1, F0, F0, F2, F1, F0]),
        (8, [F0, F1, F2, F2, F1, F1, F0]),
    ]
    draw_rows(img, 6, coil1_rows)

    # Brass Clip 1 on upper-middle end of Coil 1
    Y0, Y1, Y2, Y3, Y4, Y5 = yel[0], yel[1], yel[2], yel[3], yel[4], yel[5]
    clip1_rows = [
        (13, [Y0, Y5, Y4, Y0]),
        (13, [Y1, Y3, Y2, Y0]),
    ]
    draw_rows(img, 6, clip1_rows)

    # Coil 2: Back-right deep chestnut/walnut leather coil (cha)
    C0, C1, C2, C3, C4, C5, C6 = cha[0], cha[1], cha[2], cha[3], cha[4], cha[5], cha[6]
    coil2_rows = [
        (18, [C0, C4, C5, C4, C3, C0]),
        (17, [C0, C4, C6, C4, C1, C0, C3, C0]),
        (16, [C0, C4, C3, C0, C4, C5, C4, C1, C2, C0]),
        (16, [C0, C3, C2, C4, C3, C0, C0, C2, C1, C0]),
        (17, [C0, C2, C2, C3, C2, C2, C1, C0]),
    ]
    draw_rows(img, 7, coil2_rows)

    # Brass Clip 2 resting on front-right turn of Coil 2
    clip2_rows = [
        (20, [Y0, Y5, Y4, Y0]),
        (20, [Y1, Y4, Y2, Y0]),
    ]
    draw_rows(img, 9, clip2_rows)

    # Coil 3: Foreground oxblood red-brown hound leather coil (maple + red[5])
    M0, M1, M2, M3, M4, M5 = maple[0], maple[1], maple[2], maple[3], maple[4], maple[5]
    R5 = red[5]
    coil3_rows = [
        (11, [M0, M4, M5, R5, M5, M4, M3, M0]),
        (10, [M0, M4, M5, M3, M0, M0, M2, M3, M2, M0]),
        (9, [M0, M4, M3, M0, M4, M5, M4, M3, M1, M2, M0]),
        (9, [M0, M3, M4, M5, M3, M1, M0, M2, M3, M1, M0]),
        (10, [M0, M4, M5, M3, M2, M2, M2, M1, M0]),
    ]
    draw_rows(img, 8, coil3_rows)

    # 5. Front rolled braided wicker rim overlapping lower edges of coils
    for (x, y) in sorted(rim_ring):
        if y >= 9:
            put_px(img, x, y, shade_rim_pixel(x, y, is_front=True))

    # 6. Braided leather leash end hanging over the front rim + Brass Clip 3
    # Cast shadow on basket wall to the right of the hanging strap
    strap_shadows = [
        (14, 13, cedar[0]),
        (14, 14, cedar[0]),
        (14, 15, cedar[1]),
        (13, 16, cedar[1]),
        (13, 17, cedar[1]),
        (13, 18, cedar[1]),
        (13, 19, cedar[1]),
        (12, 20, cedar[1]),
        (12, 21, cedar[1]),
        (12, 22, cedar[0]),
        (12, 23, cedar[0]),
        (12, 24, cedar[0]),
    ]
    for sx, sy, scol in strap_shadows:
        if (sx, sy) in whole_basket:
            put_px(img, sx, sy, scol)

    hanging_strap_rows = [
        (10, [M0, M4, M5, M2]),      # y=11: rises out of foreground Coil 3
        (10, [M0, R5, M5, M0]),      # y=12: crests top of front wicker rim
        (10, [M0, M5, R5, M0]),      # y=13: bends over front of wicker rim
        (10, [M0, M4, M5, M0]),      # y=14: drops below rim lip
        (10, [M0, M5, M3, M0]),      # y=15: braided strap texture
        (9, [M0, M4, M5, M0]),       # y=16: gentle S-drape left
        (9, [M0, M5, M3, M0]),       # y=17
        (9, [M0, M3, M4, M0]),       # y=18
        (9, [M0, M4, M2, M0]),       # y=19
        (8, [M0, M4, M3, M0]),       # y=20
        (8, [M0, M3, M4, M0]),       # y=21
        (8, [M0, M4, M2, M0]),       # y=22
        (8, [M0, M3, M2, M0]),       # y=23
        (8, [M0, M2, M3, M0]),       # y=24: reaches front-left base
        (7, [Y0, Y4, Y5, Y2, Y0]),   # y=25: brass swivel collar on strap end
        (6, [Y0, Y5, Y3, Y2, Y0]),   # y=26: brass trigger-snap body
        (5, [Y0, Y4, ink[0], Y3, Y0]),  # y=27: open brass snap-hook loop
        (5, [Y0, Y3, Y2, Y0]),       # y=28: curved brass hook tip on ground
    ]
    draw_rows(img, 11, hanging_strap_rows)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_hound_leash_basket()
    validate_sprite(sprite, (32, 32))
    out_path = os.path.join(str(out_dir), "fa-hound-leash-basket.png")
    sprite.save(out_path, "PNG")


if __name__ == "__main__":
    main()