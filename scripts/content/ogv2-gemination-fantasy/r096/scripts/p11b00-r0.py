import math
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def validate_image(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_bassinet() -> Image.Image:
    """
    fa-court-swan-neck-bassinet (32x32):
    Baby cradle seen from the side at a 3/4 top-down angle:
    an oval white woven basket with blue bedding and a blue coverlet folded
    over the front rim, resting on a walnut wooden rocker base, with one
    gold ring handle mounted at the head (left) end.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    white = PAL["white"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows under back & front rocker touch points
    for x in range(13, 21):
        put(img, x, 26, asphalt[2])
    for x in range(9, 26):
        put(img, x, 29, asphalt[2] if (x < 12 or x > 22) else asphalt[1])
    for x in range(12, 23):
        put(img, x, 30, asphalt[2] if (x < 14 or x > 20) else asphalt[1])

    # 2. Back wooden rocker rail and back support posts (3/4 depth offset)
    def y_back_rocker(x: float) -> float:
        return 25.0 + 0.09 * (x - 16.8) - 0.024 * ((x - 16.8) ** 2)

    for x in range(6, 27):
        yb = int(round(y_back_rocker(x)))
        put(img, x, yb - 1, wood[0])
        put(img, x, yb, wood[3] if x < 16 else wood[2])
        put(img, x, yb + 1, wood[0])

    # Back support posts
    for bx in (10, 21):
        yb = int(round(y_back_rocker(bx)))
        for y in range(20, yb):
            put(img, bx - 1, y, wood[0])
            put(img, bx, y, wood[2])
            put(img, bx + 1, y, wood[0])

    # 3. 3D swept oval white basket hull (angled in 3/4 view with slight head rise on left)
    def tilt_offset(x: float, s: float = 0.0) -> float:
        tilt = 0.11 * (x - 17.5)
        hood = -1.1 * (((12.5 - x) / 6.0) ** 1.5) * (1.0 - 0.7 * s) if x < 12.5 else 0.0
        return tilt + hood

    hull_mask = set()
    for y in range(4, 26):
        for x in range(5, 30):
            inside = False
            for step in range(41):
                s = step / 40.0
                cx = 17.5
                cy = 11.6 + 7.5 * s + tilt_offset(x, s)
                rx = 11.2 * (1.0 - 0.24 * (s ** 1.6))
                ry = 4.2 * (1.0 - 0.34 * (s ** 1.6))
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    inside = True
                    break
            if inside:
                hull_mask.add((x, y))

    rim_outer_mask = set()
    interior_mask = set()
    for (x, y) in hull_mask:
        cy_top = 11.6 + tilt_offset(x, 0.0)
        if ((x - 17.5) / 11.2) ** 2 + ((y - cy_top) / 4.3) ** 2 <= 1.0:
            rim_outer_mask.add((x, y))
        cy_in = 11.8 + tilt_offset(x, 0.0)
        if ((x - 17.5) / 9.6) ** 2 + ((y - cy_in) / 3.0) ** 2 <= 1.0:
            interior_mask.add((x, y))

    # Front rim lower edge per column for under-rim shadow & folded coverlet placement
    front_rim_y = {}
    for x in range(6, 29):
        ys = [y for (px, y) in rim_outer_mask if px == x]
        if ys:
            front_rim_y[x] = max(ys)

    hull_bottom_y = {}
    for x in range(6, 29):
        ys = [y for (px, y) in hull_mask if px == x]
        if ys:
            hull_bottom_y[x] = max(ys)

    # Render woven white exterior basket wall
    for (x, y) in hull_mask:
        is_silhouette_edge = any(
            (x + dx, y + dy) not in hull_mask for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_silhouette_edge:
            put(img, x, y, white[0])
            continue

        if (x, y) not in rim_outer_mask:
            lx = max(0.0, min(1.0, (x - 6.5) / 21.5))
            y_top = front_rim_y.get(x, 15)
            y_bot = max(y_top + 1, hull_bottom_y.get(x, 22))
            ly = max(0.0, min(1.0, (y - y_top) / (y_bot - y_top)))

            val = 6.0 - 2.9 * lx - 1.7 * (ly ** 1.3)
            # Subtle woven wicker basket texture
            if (x + y) % 2 == 0 and (x % 3 != 1):
                val += 0.45
            else:
                val -= 0.35

            # Crisp 3D overhang shadow right under the rolled basket rim
            if y == y_top + 1:
                val -= 1.5

            idx = max(1, min(6, int(round(val))))
            put(img, x, y, white[idx])

    # 4. Rolled white top rim
    for (x, y) in rim_outer_mask - interior_mask:
        is_silhouette_edge = any(
            (x + dx, y + dy) not in hull_mask for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_silhouette_edge:
            put(img, x, y, white[0])
            continue

        # Inner edge bordering the bedding opening
        if (x, y + 1) in interior_mask:
            put(img, x, y, white[2] if x < 18 else white[1])
        elif (x, y - 1) in interior_mask:
            put(img, x, y, white[6] if x < 21 else white[5])
        else:
            if x <= 16:
                put(img, x, y, white[6])
            elif x <= 23:
                put(img, x, y, white[5])
            else:
                put(img, x, y, white[4])

    # 5. Basket interior: inner wall, plump head pillow (left), and quilted blue bedding
    for (x, y) in sorted(interior_mask):
        # 1px exposed inner back basket wall at top of interior opening
        if (x, y - 1) not in interior_mask:
            put(img, x, y, white[3] if x < 16 else white[4])
            continue

        # Head pillow nestled at left end
        if x <= 13 or (x == 14 and y <= 12):
            if x == 14 or (x == 13 and y >= 12):
                put(img, x, y, cream[2] if y <= 11 else cream[1])
            elif x <= 11 and y <= 10:
                put(img, x, y, cream[6])
            elif y <= 11:
                put(img, x, y, cream[5])
            else:
                put(img, x, y, cream[4] if x <= 11 else cream[3])
        else:
            # Quilted blue mattress/blanket
            if (x, y - 2) not in interior_mask:
                put(img, x, y, blue[2])
            else:
                fold = (x + 2 * y) % 5
                if x >= 23:
                    put(img, x, y, blue[3] if fold < 2 else blue[2])
                elif fold == 0:
                    put(img, x, y, blue[5])
                elif fold in (1, 2, 3):
                    put(img, x, y, blue[4])
                else:
                    put(img, x, y, blue[3])

    # 6. Blue coverlet folded neatly over the front rim
    for x in range(14, 24):
        yf = front_rim_y.get(x, 16)
        if x in (14, 23):
            put(img, x, yf - 1, blue[2])
            for y in range(yf, yf + 3):
                put(img, x, y, blue[0])
            if (x, yf + 3) in hull_mask:
                put(img, x, yf + 3, white[1])
        else:
            # Smooth transition from interior bedding over the rim
            put(img, x, yf - 1, blue[4] if x < 20 else blue[3])
            # Top fold highlight bending over the white rim
            put(img, x, yf, blue[5] if x <= 20 else blue[4])
            # Hanging front face of coverlet
            if x <= 17:
                mid_col = blue[4]
            elif x <= 20:
                mid_col = blue[3]
            else:
                mid_col = blue[2]
            put(img, x, yf + 1, mid_col)
            # Light blue decorative hem trim
            trim_col = blue[5] if x <= 18 else (blue[4] if x <= 21 else blue[3])
            put(img, x, yf + 2, trim_col)
            # Bottom outline
            put(img, x, yf + 3, blue[0])
            # Soft cast shadow onto white basket below flap
            if (x, yf + 4) in hull_mask and any(
                (x + dx, yf + 4 + dy) in hull_mask for (dx, dy) in ((-1, 0), (1, 0), (0, 1))
            ):
                put(img, x, yf + 4, white[1])

    # 1px right-side cast shadow from folded coverlet onto white basket
    yf_r = front_rim_y.get(23, 16)
    for sy in range(yf_r + 1, yf_r + 4):
        if (24, sy) in hull_mask:
            put(img, 24, sy, white[1])

    # 7. Front walnut wooden rocker base (support legs, cross ties, curved rocker rail)
    def y_front_rocker(x: float) -> float:
        return 28.0 + 0.08 * (x - 17.5) - 0.024 * ((x - 17.5) ** 2)

    # Transverse wooden stretcher ties linking back and front legs
    put(img, 10, 24, wood[2])
    put(img, 10, 25, wood[0])
    put(img, 22, 25, wood[2])
    put(img, 22, 26, wood[0])

    # Front turned walnut legs connecting basket bottom down to front rocker
    for lx, core_col in ((11, wood[5]), (23, wood[4])):
        y_start = hull_bottom_y.get(lx, 21)
        y_end = int(round(y_front_rocker(lx)))
        for y in range(y_start, y_end):
            put(img, lx - 1, y, wood[0])
            put(img, lx, y, core_col)
            put(img, lx + 1, y, wood[0])

    # Curved front walnut rocker rail
    for x in range(5, 30):
        yf = int(round(y_front_rocker(x)))
        if x not in (11, 23):
            put(img, x, yf - 1, wood[0])
        if x <= 11:
            rc = wood[6]
        elif x <= 18:
            rc = wood[5]
        elif x <= 24:
            rc = wood[4]
        else:
            rc = wood[3]
        put(img, x, yf, rc)
        put(img, x, yf + 1, wood[0])

    # Scrolled walnut end tips on front rocker
    put(img, 4, 21, wood[0])
    put(img, 4, 22, wood[6])
    put(img, 3, 22, wood[0])
    put(img, 4, 23, wood[0])

    put(img, 30, 24, wood[0])
    put(img, 30, 25, wood[4])
    put(img, 31, 25, wood[0])
    put(img, 30, 26, wood[0])

    # 8. ONE gold ring handle mounted at the head end (left), with clear ring hole
    # Gold mounting bracket attached to head end of basket
    put(img, 5, 9, yellow[0])
    put(img, 6, 9, yellow[0])
    put(img, 5, 10, yellow[5])
    put(img, 6, 10, yellow[4])
    put(img, 7, 10, yellow[0])
    put(img, 5, 11, yellow[3])
    put(img, 6, 11, yellow[2])
    put(img, 7, 11, yellow[0])
    put(img, 6, 12, yellow[0])

    # Open gold ring hanging from bracket (x=1..5, y=10..16, transparent hole at x=3, y=12..14)
    for x in (2, 3, 4):
        put(img, x, 10, yellow[0])
        put(img, x, 16, yellow[0])
    for y in range(11, 16):
        put(img, 1, y, yellow[0])
        if y >= 12:
            put(img, 5, y, yellow[0])

    # Gold torus body of the ring
    put(img, 2, 11, yellow[5])
    put(img, 3, 11, yellow[5])
    put(img, 4, 11, yellow[4])

    put(img, 2, 12, yellow[5])
    put(img, 4, 12, yellow[3])

    put(img, 2, 13, yellow[4])
    put(img, 4, 13, yellow[3])

    put(img, 2, 14, yellow[4])
    put(img, 4, 14, yellow[2])

    put(img, 2, 15, yellow[3])
    put(img, 3, 15, yellow[2])
    put(img, 4, 15, yellow[1])

    return img


def draw_rosewater_sprinkler() -> Image.Image:
    """
    fa-court-rosewater-sprinkler (32x32):
    3/4 top-down pink porcelain jar standing on three gold feet, with a narrow
    central neck, three thin curved spouts rising from its shoulder, a curved
    horizontal gold band, and a painted rose on its plain glossy belly (no dots).
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pink = PAL["pink"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    foliage = PAL["foliage"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the three gold feet
    for x in range(8, 24):
        put(img, x, 29, asphalt[2] if (x < 11 or x > 20) else asphalt[1])
    for x in range(11, 21):
        put(img, x, 30, asphalt[2] if (x < 13 or x > 18) else asphalt[1])

    # 2. Spout 3 (back-left shoulder spout, drawn behind/into upper-left shoulder)
    # Rises from (11,12) -> (11,11) -> (10,10..7) -> (9,6) -> gold nozzle tip at (8,5)
    spout3_pink = [
        (11, 11, pink[3]),
        (10, 10, pink[4]),
        (10, 9, pink[4]),
        (10, 8, pink[4]),
        (10, 7, pink[4]),
        (9, 6, pink[4]),
    ]
    for (sx, sy, _) in spout3_pink:
        for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            put(img, sx + dx, sy + dy, pink[0])
    for (sx, sy, col) in spout3_pink:
        put(img, sx, sy, col)
    # Gold nozzle tip on Spout 3
    for (dx, dy) in ((-1, 0), (1, 0), (0, -1)):
        put(img, 8 + dx, 5 + dy, yellow[0])
    put(img, 7, 6, yellow[0])
    put(img, 8, 5, yellow[5])

    # 3. Pink porcelain jar body (plump globular jar with clear 3/4 shoulder dome)
    row_spans = {
        11: (11, 20),
        12: (9, 22),
        13: (8, 23),
        14: (7, 24),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (7, 24),
        22: (7, 24),
        23: (8, 23),
        24: (9, 22),
        25: (10, 21),
        26: (11, 20),
        27: (13, 18),
    }

    body_mask = set()
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            body_mask.add((x, y))

    # 3/4 equator latitude curve for the horizontal gold band
    def y_gold_band(x: int) -> int:
        u = max(-1.0, min(1.0, (x - 15.5) / 10.0))
        return int(round(15.1 + 2.1 * math.sqrt(max(0.0, 1.0 - u * u))))

    for (x, y) in sorted(body_mask):
        is_edge = any(
            (x + dx, y + dy) not in body_mask for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        # Keep seamless join where Spout 3 rises from back-left shoulder at (11, 11)
        if (x, y) == (11, 11):
            put(img, x, y, pink[3])
            continue

        yb = y_gold_band(x)
        in_band = (y == yb or y == yb + 1)

        if is_edge:
            put(img, x, y, yellow[0] if in_band else pink[0])
            continue

        if in_band:
            # Gleaming curved horizontal gold band
            if y == yb:
                if x <= 11:
                    put(img, x, y, yellow[5])
                elif x <= 16:
                    put(img, x, y, yellow[4])
                elif x <= 20:
                    put(img, x, y, yellow[3])
                else:
                    put(img, x, y, yellow[2])
            else:
                if x <= 11:
                    put(img, x, y, yellow[4])
                elif x <= 17:
                    put(img, x, y, yellow[3])
                elif x <= 21:
                    put(img, x, y, yellow[2])
                else:
                    put(img, x, y, yellow[1])
            continue

        # Smooth, plain glossy pink porcelain shading (top-left light, zero dots)
        if y < yb:
            # 3/4 top-down shoulder plane
            if x <= 13 and y <= 14:
                put(img, x, y, pink[5])
            elif x <= 17:
                put(img, x, y, pink[4])
            elif x <= 21:
                put(img, x, y, pink[3])
            else:
                put(img, x, y, pink[2])
        else:
            # Plain rounded front belly
            dist_right = (x - 6) / 19.0
            dist_bot = max(0.0, (y - 18) / 8.5)
            # Clean vertical porcelain glaze specular strip on upper-left curve
            if x in (8, 9) and 18 <= y <= 22:
                put(img, x, y, pink[5])
            else:
                val = 4.4 - 2.3 * dist_right - 1.2 * (dist_bot ** 1.5)
                idx = max(1, min(4, int(round(val))))
                put(img, x, y, pink[idx])

    # 4. Narrow central porcelain neck with 3/4 top oval rim opening & gold collar
    # Gold collar where narrow neck meets the shoulder dome (y=11, x=13..18)
    put(img, 13, 11, yellow[0])
    put(img, 14, 11, yellow[5])
    put(img, 15, 11, yellow[4])
    put(img, 16, 11, yellow[3])
    put(img, 17, 11, yellow[2])
    put(img, 18, 11, yellow[0])

    # Slight flare at neck base (y=10, x=13..18)
    put(img, 13, 10, pink[0])
    put(img, 14, 10, pink[5])
    put(img, 15, 10, pink[4])
    put(img, 16, 10, pink[3])
    put(img, 17, 10, pink[2])
    put(img, 18, 10, pink[0])

    # Narrow vertical neck shaft (y=5..9, x=14..17)
    for y in range(5, 10):
        put(img, 14, y, pink[0])
        put(img, 15, y, pink[5] if y <= 7 else pink[4])
        put(img, 16, y, pink[3] if y <= 7 else pink[2])
        put(img, 17, y, pink[0])

    # Flared 3/4 top mouth of narrow neck (y=2..4)
    for x in range(14, 18):
        put(img, x, 2, pink[0])
    put(img, 13, 3, pink[0])
    put(img, 14, 3, pink[5])
    put(img, 15, 3, pink[1])  # Shaded interior opening of narrow mouth
    put(img, 16, 3, pink[0])  # Deep shadow inside mouth
    put(img, 17, 3, pink[3])
    put(img, 18, 3, pink[0])

    put(img, 13, 4, pink[0])
    put(img, 14, 4, pink[5])
    put(img, 15, 4, pink[5])
    put(img, 16, 4, pink[4])
    put(img, 17, 4, pink[2])
    put(img, 18, 4, pink[0])

    # 5. Spout 1 (front-left) and Spout 2 (front-right): thin curved spouts rising from shoulder
    # Spout 1 rises from front-left shoulder (8..9, 14) up-left to gold tip at (4, 7)
    spout1_pink = [
        (7, 13, pink[4]),
        (6, 12, pink[5]),
        (5, 11, pink[5]),
        (5, 10, pink[5]),
        (5, 9, pink[5]),
        (5, 8, pink[5]),
    ]
    for (sx, sy, _) in spout1_pink:
        for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (sx + dx, sy + dy) not in body_mask:
                put(img, sx + dx, sy + dy, pink[0])
    for (sx, sy, col) in spout1_pink:
        put(img, sx, sy, col)
    # Seamless shoulder attachment highlight & subtle 3D join crease
    put(img, 8, 13, pink[5])
    put(img, 8, 14, pink[5])
    put(img, 9, 14, pink[4])
    put(img, 9, 15, pink[3])
    # Gold nozzle tip on Spout 1
    put(img, 4, 6, yellow[0])
    put(img, 3, 7, yellow[0])
    put(img, 5, 7, yellow[0])
    put(img, 3, 8, yellow[0])
    put(img, 4, 7, yellow[5])

    # Spout 2 rises from front-right shoulder (22..23, 14) up-right to gold tip at (27, 7)
    spout2_pink = [
        (24, 13, pink[3]),
        (25, 12, pink[3]),
        (26, 11, pink[4]),
        (26, 10, pink[4]),
        (26, 9, pink[4]),
        (26, 8, pink[4]),
    ]
    for (sx, sy, _) in spout2_pink:
        for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (sx + dx, sy + dy) not in body_mask:
                put(img, sx + dx, sy + dy, pink[0])
    for (sx, sy, col) in spout2_pink:
        put(img, sx, sy, col)
    # Seamless shoulder attachment on right shoulder
    put(img, 23, 13, pink[3])
    put(img, 23, 14, pink[3])
    put(img, 22, 14, pink[2])
    put(img, 22, 15, pink[1])
    # Gold nozzle tip on Spout 2
    put(img, 27, 6, yellow[0])
    put(img, 26, 7, yellow[0])
    put(img, 28, 7, yellow[0])
    put(img, 28, 8, yellow[0])
    put(img, 27, 7, yellow[4])

    # 6. Painted rose motif centered on the plain pink belly (contiguous petals + leaves, zero dots)
    rose_pixels = [
        # Upper petals
        (14, 20, red[5]),
        (15, 20, red[4]),
        (16, 20, red[3]),
        # Mid-upper spiral petals
        (13, 21, red[5]),
        (14, 21, red[2]),
        (15, 21, red[5]),
        (16, 21, red[2]),
        (17, 21, red[3]),
        # Full rose cup
        (13, 22, red[4]),
        (14, 22, red[3]),
        (15, 22, red[1]),
        (16, 22, red[4]),
        (17, 22, red[2]),
        # Lower cupped petals
        (14, 23, red[2]),
        (15, 23, red[3]),
        (16, 23, red[1]),
        # Contiguous left leaf
        (11, 22, foliage[5]),
        (12, 22, foliage[4]),
        (12, 23, foliage[3]),
        (13, 23, foliage[2]),
        # Contiguous right leaf
        (18, 22, foliage[4]),
        (19, 22, foliage[5]),
        (17, 23, foliage[3]),
        (18, 23, foliage[3]),
        (19, 23, foliage[2]),
        # Calyx & short stem base
        (15, 24, foliage[3]),
        (16, 24, foliage[2]),
    ]
    for (rx, ry, rcol) in rose_pixels:
        put(img, rx, ry, rcol)

    # 7. Three sculpted gold feet supporting the base
    # Left gold foot (x=8..11, y=25..29)
    left_foot = [
        (9, 25, yellow[0]), (10, 25, yellow[0]),
        (9, 26, yellow[0]), (10, 26, yellow[5]), (11, 26, yellow[0]),
        (8, 27, yellow[0]), (9, 27, yellow[5]), (10, 27, yellow[3]), (11, 27, yellow[0]),
        (8, 28, yellow[0]), (9, 28, yellow[4]), (10, 28, yellow[2]), (11, 28, yellow[0]),
        (8, 29, yellow[0]), (9, 29, yellow[0]), (10, 29, yellow[0]),
    ]
    for (fx, fy, fcol) in left_foot:
        put(img, fx, fy, fcol)

    # Right gold foot (x=20..23, y=25..29)
    right_foot = [
        (21, 25, yellow[0]), (22, 25, yellow[0]),
        (20, 26, yellow[0]), (21, 26, yellow[3]), (22, 26, yellow[0]),
        (20, 27, yellow[0]), (21, 27, yellow[3]), (22, 27, yellow[2]), (23, 27, yellow[0]),
        (20, 28, yellow[0]), (21, 28, yellow[2]), (22, 28, yellow[1]), (23, 28, yellow[0]),
        (21, 29, yellow[0]), (22, 29, yellow[0]), (23, 29, yellow[0]),
    ]
    for (fx, fy, fcol) in right_foot:
        put(img, fx, fy, fcol)

    # Center-front gold foot (1px lower in 3/4 perspective: x=14..17, y=26..30)
    center_foot = [
        (15, 26, yellow[0]), (16, 26, yellow[0]),
        (14, 27, yellow[0]), (15, 27, yellow[5]), (16, 27, yellow[3]), (17, 27, yellow[0]),
        (14, 28, yellow[0]), (15, 28, yellow[4]), (16, 28, yellow[2]), (17, 28, yellow[0]),
        (14, 29, yellow[0]), (15, 29, yellow[3]), (16, 29, yellow[1]), (17, 29, yellow[0]),
        (15, 30, yellow[0]), (16, 30, yellow[0]),
    ]
    for (fx, fy, fcol) in center_foot:
        put(img, fx, fy, fcol)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-court-swan-neck-bassinet": draw_bassinet(),
        "fa-court-rosewater-sprinkler": draw_rosewater_sprinkler(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()