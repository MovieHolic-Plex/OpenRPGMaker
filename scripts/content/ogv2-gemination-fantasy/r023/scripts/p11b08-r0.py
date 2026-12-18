import math
import os
import random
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def get_a(img: Image.Image, x: int, y: int) -> int:
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))[3]
    return 0


def draw_contact_shadow(img: Image.Image) -> None:
    cx, cy = 16.3, 23.1
    rx, ry = 13.7, 7.0
    for y in range(16, 31):
        for x in range(2, 31):
            d2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d2 <= 1.0:
                if d2 <= 0.85:
                    put(img, x, y, PAL["asphalt"][0])
                else:
                    put(img, x, y, PAL["asphalt"][1])


def draw_lower_coil_tier(img: Image.Image, cx: float, cy: float, rx: float, ry: float) -> None:
    straw = PAL["straw"]

    def inside(px: int, py: int) -> bool:
        return ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 <= 1.0

    for y in range(32):
        for x in range(32):
            if not inside(x, y):
                continue
            is_border = not (
                inside(x - 1, y)
                and inside(x + 1, y)
                and inside(x, y - 1)
                and inside(x, y + 1)
            )
            if is_border:
                put(img, x, y, straw[0])
                continue

            # Front braided rope cylinder shading
            if x <= 11:
                shade = 3
            elif x <= 19:
                shade = 2
            else:
                shade = 1

            # Upper bulge of the rope wrap gets extra top-left bounce
            if not inside(x, y + 2):
                pass
            elif x <= 21:
                shade = min(4, shade + 1)

            twist = (x + y * 2) % 4
            if twist == 0:
                shade = max(1, shade - 1)
            elif twist == 2 and x <= 17:
                shade = min(4, shade + 1)

            put(img, x, y, straw[shade])


def draw_top_coil_deck(img: Image.Image) -> None:
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]
    cx, cy = 15.5, 15.2
    rx = 13.5
    ry_back = 6.3
    ry_front = 7.2

    def norm_r(px: int, py: int) -> float:
        ry = ry_front if py > cy else ry_back
        return math.sqrt(((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2)

    def inside(px: int, py: int) -> bool:
        return norm_r(px, py) <= 1.0

    for y in range(32):
        for x in range(32):
            if not inside(x, y):
                continue
            is_border = not (
                inside(x - 1, y)
                and inside(x + 1, y)
                and inside(x, y - 1)
                and inside(x, y + 1)
            )
            if is_border:
                put(img, x, y, straw[0])
                continue

            r = norm_r(x, y)
            nx = (x - cx) / rx
            ny = (y - cy) / (ry_front if y > cy else ry_back)
            light = -0.58 * nx - 0.68 * ny

            # Center coil hollow well
            if r < 0.22:
                put(img, x, y, asphalt[0] if r < 0.14 else straw[0])
                continue

            # Concentric grooves separating the 3 coiled hawser wraps
            if 0.44 <= r < 0.50 or 0.70 <= r < 0.76:
                put(img, x, y, straw[1] if light > 0.15 else straw[0])
                continue

            if r < 0.44:
                t = (r - 0.22) / 0.22
            elif r < 0.70:
                t = (r - 0.50) / 0.20
            else:
                t = (r - 0.76) / 0.24

            crown = 1.0 - abs(t - 0.45) * 1.5
            theta = math.atan2(y - cy, (x - cx) * 0.5)
            twist_idx = int(round(theta * 5.5 + r * 6.0)) % 3
            twist_mod = -0.25 if twist_idx == 0 else (0.18 if twist_idx == 1 else 0.0)

            val = 2.5 + light * 1.35 + crown * 0.95 + twist_mod
            shade = max(1, min(5, int(round(val))))
            put(img, x, y, straw[shade])


def cast_deadeye_shadow_on_coil(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float, depth: int
) -> None:
    straw = PAL["straw"]
    scx = cx + 0.8
    scy = cy + depth + 0.9
    for y in range(32):
        for x in range(32):
            if get_a(img, x, y) == 0:
                continue
            d2 = ((x - scx) / (rx + 0.3)) ** 2 + ((y - scy) / (ry + 0.4)) ** 2
            if d2 <= 1.0:
                put(img, x, y, straw[0] if d2 <= 0.78 else straw[1])


def draw_iron_lug_top_left(img: Image.Image) -> None:
    s = PAL["steel"]
    pixels = {
        (3, 2): s[0], (4, 2): s[0],
        (2, 3): s[0], (3, 3): s[5], (4, 3): s[4], (5, 3): s[0],
        (2, 4): s[0], (3, 4): s[0], (4, 4): s[3], (5, 4): s[5], (6, 4): s[0],
        (2, 5): s[0], (3, 5): s[2], (4, 5): s[1], (5, 5): s[3],
        (3, 6): s[0], (4, 6): s[2],
    }
    for (x, y), col in pixels.items():
        put(img, x, y, col)


def draw_iron_lug_bottom_right(img: Image.Image) -> None:
    s = PAL["steel"]
    pixels = {
        (27, 16): s[4], (28, 16): s[0],
        (26, 17): s[5], (27, 17): s[5], (28, 17): s[4], (29, 17): s[0],
        (26, 18): s[3], (27, 18): s[4], (28, 18): s[0], (29, 18): s[3], (30, 18): s[0],
        (26, 19): s[2], (27, 19): s[2], (28, 19): s[0], (29, 19): s[2], (30, 19): s[0],
        (26, 20): s[1], (27, 20): s[1], (28, 20): s[2], (29, 20): s[1], (30, 20): s[0],
        (26, 21): s[0], (27, 21): s[0], (28, 21): s[1], (29, 21): s[0],
        (28, 22): s[0],
    }
    for (x, y), col in pixels.items():
        put(img, x, y, col)


def draw_deadeye_block(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    depth: int,
    lug_side: str,
) -> None:
    steel = PAL["steel"]
    wood = PAL["wood"]

    if lug_side == "top_left":
        draw_iron_lug_top_left(img)

    rx_w = rx - 1.5
    ry_w = ry - 1.15

    def in_outer(px: int, py: int) -> bool:
        return ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 <= 1.0

    def in_cyl(px: int, py: int) -> bool:
        return any(in_outer(px, py - d) for d in range(depth + 1))

    def in_wood(px: int, py: int) -> bool:
        return ((px - cx) / rx_w) ** 2 + ((py - cy) / ry_w) ** 2 <= 1.0

    # 1. Cylindrical 3/4 front face wrapped in heavy forged iron strap
    for y in range(32):
        for x in range(32):
            if not in_cyl(x, y) or in_outer(x, y):
                continue
            is_cyl_border = not (
                in_cyl(x - 1, y)
                and in_cyl(x + 1, y)
                and in_cyl(x, y - 1)
                and in_cyl(x, y + 1)
            )
            if is_cyl_border:
                put(img, x, y, steel[0])
                continue

            dy_wall = 1
            while dy_wall <= depth and not in_outer(x, y - dy_wall):
                dy_wall += 1

            nx = (x - cx) / rx
            if dy_wall == 1:
                if nx < -0.1:
                    col = steel[4]
                elif nx < 0.35:
                    col = steel[3]
                else:
                    col = steel[2]
            elif dy_wall == 2:
                if -0.55 <= nx <= -0.30:
                    col = steel[6]
                elif nx < -0.05:
                    col = steel[5]
                elif nx < 0.35:
                    col = steel[4]
                else:
                    col = steel[2]
            else:
                if nx < -0.1:
                    col = steel[3]
                elif nx < 0.35:
                    col = steel[2]
                else:
                    col = steel[1]
            put(img, x, y, col)

    # Rivet detail on front forged iron band
    riv_x = int(round(cx + 1))
    riv_y = int(round(cy + ry + 1.5))
    if in_cyl(riv_x, riv_y) and not in_outer(riv_x, riv_y):
        put(img, riv_x, riv_y, steel[1])
        if in_cyl(riv_x - 1, riv_y) and not in_outer(riv_x - 1, riv_y):
            put(img, riv_x - 1, riv_y, steel[5])

    # 2. Top elliptical plane: forged iron strap lip + domed tarred elm face
    for y in range(32):
        for x in range(32):
            if not in_outer(x, y):
                continue

            is_sil_border = not (
                in_cyl(x - 1, y)
                and in_cyl(x + 1, y)
                and in_cyl(x, y - 1)
                and in_cyl(x, y + 1)
            )
            if is_sil_border:
                put(img, x, y, steel[0])
                continue

            nx = (x - cx) / rx
            ny = (y - cy) / ry

            if not in_wood(x, y):
                # Forged iron collar rim
                s_val = nx + ny
                if s_val < -0.35:
                    put(img, x, y, steel[5])
                elif s_val < 0.30:
                    put(img, x, y, steel[4])
                elif s_val < 0.80:
                    put(img, x, y, steel[3])
                else:
                    put(img, x, y, steel[2])
                continue

            # Seam between round wooden block and enclosing iron strap
            is_wood_seam = not (
                in_wood(x - 1, y)
                and in_wood(x + 1, y)
                and in_wood(x, y - 1)
                and in_wood(x, y + 1)
            )
            if is_wood_seam:
                put(img, x, y, wood[0] if (nx + ny < -0.2 or nx + ny > 0.45) else wood[1])
                continue

            wx = (x - cx) / rx_w
            wy = (y - cy) / ry_w
            wr2 = wx * wx + wy * wy
            wlight = -0.55 * wx - 0.65 * wy + 0.25 * (1.0 - wr2)
            grain = -0.14 if ((y * 3 + x) % 5 == 0) else 0.0
            total = wlight + grain

            if total > 0.50:
                put(img, x, y, wood[6])
            elif total > 0.20:
                put(img, x, y, wood[5])
            elif total > -0.10:
                put(img, x, y, wood[4])
            elif total > -0.38:
                put(img, x, y, wood[3])
            else:
                put(img, x, y, wood[2])

    if lug_side == "bottom_right":
        draw_iron_lug_bottom_right(img)


def draw_holes_and_threaded_lanyards(img: Image.Image) -> None:
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    straw = PAL["straw"]
    cream = PAL["cream"]

    # 1. Bore 3 round through-holes per deadeye (subsequently partly covered by threaded rope)
    holes_a = [(10, 5), (8, 7), (6, 9)]
    for hx, hy in holes_a:
        put(img, hx, hy, wood[0])
        put(img, hx + 1, hy, wood[0])
        put(img, hx, hy + 1, darkwood[0])
        put(img, hx + 1, hy + 1, darkwood[0])

    holes_b = [(23, 11), (21, 13), (19, 15)]
    for hx, hy in holes_b:
        put(img, hx, hy, wood[0])
        put(img, hx + 1, hy, wood[0])
        put(img, hx, hy + 1, darkwood[0])
        put(img, hx + 1, hy + 1, darkwood[0])

    # 2. Matthew Walker stopper knot anchoring start of lanyard outside upper hole of Deadeye A
    put(img, 9, 5, straw[5])
    put(img, 10, 5, straw[3])
    put(img, 9, 6, straw[2])

    # 3. Three taut parallel lanyard passes threaded directly into and out of the holes
    # Strand 1 (top pass): (11, 6) -> (23, 12)
    for x in range(11, 24):
        y = 6 + (x - 11) // 2
        if x == 11:
            col = cream[5]
        elif x == 23:
            col = straw[3]
        else:
            col = straw[5] if (x % 2 == 0) else straw[4]
        put(img, x, y, col)

        if x < 23:
            under_col = straw[0] if (14 <= x <= 19) else straw[1]
            put(img, x, y + 1, under_col)

        if get_a(img, x, y - 1) == 0:
            put(img, x, y - 1, straw[0])

    # Strand 2 (middle pass): (9, 8) -> (21, 14)
    for x in range(9, 22):
        y = 8 + (x - 9) // 2
        if x == 9:
            col = cream[5]
        elif x == 21:
            col = straw[3]
        else:
            col = straw[5] if (x % 2 == 0) else straw[4]
        put(img, x, y, col)

        if x < 21:
            under_col = straw[0] if (13 <= x <= 17) else straw[1]
            put(img, x, y + 1, under_col)

    # Strand 3 (bottom pass): (7, 10) -> (19, 16)
    for x in range(7, 20):
        y = 10 + (x - 7) // 2
        if x == 7:
            col = straw[5]
        elif x == 19:
            col = straw[3]
        else:
            col = straw[4] if (x % 2 == 0) else straw[5]
        put(img, x, y, col)

        if x < 19:
            under_col = straw[0] if (11 <= x <= 16) else straw[1]
            put(img, x, y + 1, under_col)

    # 4. Loose hauling tail emerging from under Deadeye B onto the coiled hemp deck
    tail = [
        (17, 19, straw[3]),
        (16, 19, straw[4]),
        (15, 19, straw[5]),
        (14, 18, straw[4]),
        (13, 18, straw[5]),
        (12, 18, cream[5]),
    ]
    for tx, ty, tcol in tail:
        put(img, tx, ty, tcol)
        put(img, tx, ty + 1, straw[0])


def generate_deadeye_sprite() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadow
    draw_contact_shadow(img)

    # Three-tier 3/4 coiled hemp rope base
    draw_lower_coil_tier(img, cx=15.5, cy=22.0, rx=13.6, ry=6.8)
    draw_lower_coil_tier(img, cx=15.5, cy=18.8, rx=13.6, ry=6.7)
    draw_top_coil_deck(img)

    # Contact shadows where both round deadeye blocks press onto the rope coil
    cast_deadeye_shadow_on_coil(img, cx=9.0, cy=8.0, rx=6.2, ry=4.3, depth=4)
    cast_deadeye_shadow_on_coil(img, cx=22.0, cy=14.0, rx=6.2, ry=4.3, depth=4)

    # Pair of round tarred-elm deadeye blocks with forged iron rim straps & lugs
    draw_deadeye_block(img, cx=9.0, cy=8.0, rx=6.2, ry=4.3, depth=4, lug_side="top_left")
    draw_deadeye_block(img, cx=22.0, cy=14.0, rx=6.2, ry=4.3, depth=4, lug_side="bottom_right")

    # Drilled holes partly hidden by threaded lanyard ropes
    draw_holes_and_threaded_lanyards(img)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = generate_deadeye_sprite()
    validate_sprite(sprite, (32, 32))

    out_path = os.path.join(out_dir, "fa-harbor-rigging-deadeye.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()