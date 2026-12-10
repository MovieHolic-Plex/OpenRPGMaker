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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color: tuple[int, int, int, int],
) -> None:
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def build_deck_mop_tub() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    glass = PAL["glass"]
    cream = PAL["cream"]
    red = PAL["red"]
    steel = PAL["steel"]

    # 1. Soft stepped contact shadow underneath the tub
    fill_ellipse(img, 16.0, 43.6, 12.6, 3.3, asphalt[1])
    fill_ellipse(img, 15.8, 43.3, 11.2, 2.5, asphalt[0])

    # 2. Coopered tar-black tub front body (3/4 frustum)
    cx = 15.5
    body_mask: set[tuple[int, int]] = set()
    for y in range(27, 46):
        t = min(max((y - 27.0) / 14.5, 0.0), 1.0)
        hw = 12.5 - 2.0 * t
        for x in range(2, 30):
            dx = x - cx
            if abs(dx) <= hw:
                nx_bot = abs(dx) / 10.5
                if nx_bot <= 1.0:
                    y_bot = 41.3 + 3.2 * math.sqrt(max(0.0, 1.0 - nx_bot * nx_bot))
                else:
                    # Tapered upper flank boundary
                    y_bot = 27.0 + 14.3 * (12.5 - abs(dx)) / 2.0
                if y <= y_bot + 0.15:
                    body_mask.add((x, y))

    for (x, y) in body_mask:
        t = min(max((y - 27.0) / 14.5, 0.0), 1.0)
        hw = 12.5 - 2.0 * t
        nx = (x - cx) / hw

        is_edge = (
            (x - 1, y) not in body_mask
            or (x + 1, y) not in body_mask
            or (x, y + 1) not in body_mask
        )
        if is_edge:
            put(img, x, y, kuro[0])
            continue

        # Base cylindrical tar-black shading (lit from top-left)
        if -0.58 <= nx <= -0.32:
            idx = 4
        elif -0.80 <= nx < -0.58 or -0.32 < nx <= -0.05:
            idx = 3
        elif -0.96 <= nx < -0.80 or -0.05 < nx <= 0.35:
            idx = 2
        elif 0.35 < nx <= 0.72:
            idx = 1
        else:
            idx = 0

        # Vertical coopered stave seams
        for seam in (-0.68, -0.34, 0.02, 0.38, 0.72):
            if abs(nx - seam) < 0.045:
                idx = max(0, idx - 1)

        # Two curved tarred-iron barrel hoops
        sag = math.sqrt(max(0.0, 1.0 - nx * nx))
        hoop1_y = 30.8 + 3.6 * sag
        hoop2_y = 36.8 + 3.1 * sag
        if hoop1_y - 0.55 <= y <= hoop1_y + 0.55 or hoop2_y - 0.55 <= y <= hoop2_y + 0.55:
            idx = min(5, idx + 1)
            if abs(nx + 0.46) < 0.05 or abs(nx - 0.22) < 0.05:
                idx = min(6, idx + 2)
        elif (hoop1_y + 0.55 < y <= hoop1_y + 1.35) or (hoop2_y + 0.55 < y <= hoop2_y + 1.35):
            idx = max(0, idx - 1)

        put(img, x, y, kuro[idx])

    # Small side rope/iron lug handles on the tub sides
    for hy in range(29, 33):
        put(img, 2, hy, kuro[0])
        put(img, 3, hy, kuro[3] if hy < 31 else kuro[1])
        put(img, 29, hy, kuro[0])
        put(img, 28, hy, kuro[2] if hy < 31 else kuro[0])
    put(img, 3, 28, kuro[0])
    put(img, 3, 33, kuro[0])
    put(img, 28, 28, kuro[0])
    put(img, 28, 33, kuro[0])

    # 3. Tub 3/4 top plane: rim and dark soapy water interior
    rim_mask: set[tuple[int, int]] = set()
    inner_mask: set[tuple[int, int]] = set()
    for y in range(21, 33):
        for x in range(2, 30):
            dx = (x - cx) / 12.6
            dy = (y - 26.8) / 4.4
            if dx * dx + dy * dy <= 1.0:
                rim_mask.add((x, y))
            idx_x = (x - cx) / 10.3
            idx_y = (y - 27.0) / 3.0
            if idx_x * idx_x + idx_y * idx_y <= 1.0:
                inner_mask.add((x, y))

    for (x, y) in rim_mask:
        if (x, y) in inner_mask:
            continue
        is_outer = (
            (x - 1, y) not in rim_mask
            or (x + 1, y) not in rim_mask
            or (x, y - 1) not in rim_mask
            or (x, y + 1) not in rim_mask
        )
        if is_outer:
            put(img, x, y, kuro[0])
        else:
            nx = (x - cx) / 12.6
            ny = (y - 26.8) / 4.4
            if ny < 0 and nx < 0.2:
                put(img, x, y, kuro[4])
            elif nx < -0.15:
                put(img, x, y, kuro[5] if ny > 0.2 else kuro[4])
            elif nx < 0.45:
                put(img, x, y, kuro[3])
            else:
                put(img, x, y, kuro[2])

    for (x, y) in inner_mask:
        # Inner stave back wall at upper crescent, dark deck water below
        dx = (x - cx) / 10.0
        dy_water = (y - 27.8) / 2.4
        if dx * dx + dy_water * dy_water <= 1.0 and y >= 26:
            if y == 27 and -3 <= (x - 15) <= 2:
                put(img, x, y, glass[4])
            elif y <= 27 and abs(x - 15) <= 6:
                put(img, x, y, glass[2])
            elif x < 16:
                put(img, x, y, glass[1])
            else:
                put(img, x, y, glass[0])
        else:
            put(img, x, y, kuro[0] if x < 17 else kuro[1])

    # 4. Two crossing red mop handles leaning out of the tub (clean 2:1 pixel slopes)
    # Handle A (/): bottom-left inside tub (x=9..12, y=26) up-right to (x=21..24, y=2)
    for y in range(2, 27):
        x0 = 21 - (y - 2) // 2
        if y >= 24:
            # Steel ferrule binding handle to mop head
            put(img, x0, y, steel[0])
            put(img, x0 + 1, y, steel[5] if y == 24 else steel[4])
            put(img, x0 + 2, y, steel[2])
            put(img, x0 + 3, y, steel[0])
        elif y == 2:
            put(img, x0 + 1, 1, red[0])
            put(img, x0 + 2, 1, red[0])
            put(img, x0, y, red[0])
            put(img, x0 + 1, y, red[5])
            put(img, x0 + 2, y, red[4])
            put(img, x0 + 3, y, red[0])
        else:
            put(img, x0, y, red[0])
            put(img, x0 + 1, y, red[4] if (y % 2 == 0) else red[5])
            put(img, x0 + 2, y, red[3] if (y % 2 == 0) else red[2])
            put(img, x0 + 3, y, red[0])

    # Cast shadow on Handle A right below crossing
    for y in (16, 17):
        x0 = 21 - (y - 2) // 2
        put(img, x0 + 1, y, red[1])
        put(img, x0 + 2, y, red[0])

    # Handle B (\): top-left (x=7..10, y=2) down-right inside tub (x=19..22, y=26), crossing in front
    for y in range(2, 27):
        x0 = 7 + (y - 2) // 2
        if y >= 24:
            put(img, x0, y, steel[0])
            put(img, x0 + 1, y, steel[4])
            put(img, x0 + 2, y, steel[2] if y == 24 else steel[1])
            put(img, x0 + 3, y, steel[0])
        elif y == 2:
            put(img, x0 + 1, 1, red[0])
            put(img, x0 + 2, 1, red[0])
            put(img, x0, y, red[0])
            put(img, x0 + 1, y, red[5])
            put(img, x0 + 2, y, red[4])
            put(img, x0 + 3, y, red[0])
        else:
            put(img, x0, y, red[0])
            put(img, x0 + 1, y, red[4] if (y % 3 != 0) else red[5])
            put(img, x0 + 2, y, red[2] if (y % 2 == 0) else red[3])
            put(img, x0 + 3, y, red[0])

    # 5. Thick cream rope mop heads emerging from tub and folded heavily over front rim
    def draw_mop_head(x_start: int, strand_bottoms: list[int], ferrule_cx: int) -> None:
        # strand_bottoms defines bottom y for each interior column x_start+1 .. x_start+8
        cols = len(strand_bottoms)  # 8 interior columns -> 10px total width with outline
        mop_core: set[tuple[int, int]] = set()
        for i, y_end in enumerate(strand_bottoms):
            x = x_start + 1 + i
            # Arching top crest rising from ferrule inside tub up & over front rim
            dist_c = abs((i - (cols - 1) / 2.0)) / ((cols - 1) / 2.0)
            y_top = 26 + int(round(1.7 * dist_c * dist_c))
            if abs(x - ferrule_cx) <= 1:
                y_top = 26
            for y in range(y_top, y_end + 1):
                mop_core.add((x, y))

        # Contact/drop shadow cast onto the tar-black tub front face
        for (x, y) in mop_core:
            for sx, sy in ((x + 1, y + 1), (x, y + 2), (x + 1, y + 2)):
                if (sx, sy) not in mop_core and (sx, sy) in body_mask:
                    put(img, sx, sy, kuro[0])

        # Outer 1px dark cream outline around the folded rope head
        for (x, y) in mop_core:
            for nx_p, ny_p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx_p, ny_p) not in mop_core:
                    # Keep steel ferrule crisp where shaft enters top of rope head
                    if ny_p <= 26 and abs(nx_p - ferrule_cx) <= 1:
                        continue
                    put(img, nx_p, ny_p, cream[0])

        # Sculpted thick folded rope strands
        for (x, y) in mop_core:
            i = x - (x_start + 1)
            rel = i / max(1.0, cols - 1.0)
            is_groove = (i in (2, 4, 6))

            if y <= 29:
                # Top bend folding up from tub and curving over the front rim
                if rel < 0.45:
                    shade = 6 if (y in (27, 28) and not is_groove) else 5
                elif rel < 0.78:
                    shade = 4 if is_groove else 5
                else:
                    shade = 3 if is_groove else 4
            elif y == 30:
                # Rim fold highlight + crease transition
                if is_groove:
                    shade = 3 if rel < 0.6 else 2
                else:
                    shade = 6 if rel < 0.35 else (5 if rel < 0.75 else 3)
            elif y == 31:
                # Subtle under-bend compression crease right below rim lip
                shade = 2 if (is_groove or rel > 0.75) else (4 if rel < 0.4 else 3)
            else:
                # Heavy hanging twisted cotton rope locks
                twist_notch = ((y + i) % 3 == 0)
                if is_groove:
                    shade = 1 if (rel > 0.55 or twist_notch) else 2
                else:
                    if rel < 0.3:
                        shade = 4 if twist_notch else 5
                    elif rel < 0.68:
                        shade = 3 if twist_notch else 4
                    else:
                        shade = 2 if twist_notch else 3

            put(img, x, y, cream[shade])

    # Left mop head (x=5..14) and Right mop head (x=17..26), leaving center rim x=15..16 visible
    draw_mop_head(5, [37, 39, 38, 40, 40, 38, 39, 37], ferrule_cx=10)
    draw_mop_head(17, [38, 39, 40, 38, 40, 39, 38, 36], ferrule_cx=21)

    return img


def build_porthole_clock() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    yellow = PAL["yellow"]
    orange = PAL["orange"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under splayed feet and lower brass housing
    fill_ellipse(img, 16.0, 29.0, 13.0, 2.2, asphalt[1])
    fill_ellipse(img, 7.0, 29.2, 4.2, 1.5, asphalt[0])
    fill_ellipse(img, 25.0, 29.2, 4.2, 1.5, asphalt[0])
    fill_ellipse(img, 16.0, 28.6, 8.5, 1.4, asphalt[0])

    # 2. Two splayed teak feet (3/4 top planes + darker front vertical faces)
    draw = ImageDraw.Draw(img)

    # Left splayed teak foot (x=3..11, y=23..29)
    left_foot_poly = [(8, 23), (12, 24), (11, 27), (7, 29), (3, 29), (3, 27)]
    draw.polygon(left_foot_poly, fill=wood[0])
    # 3/4 angled top plane of left foot
    for px_x, px_y, sh in [
        (8, 24, 5), (9, 24, 5),
        (7, 25, 6), (8, 25, 5), (9, 25, 4), (10, 25, 3),
        (5, 26, 6), (6, 26, 6), (7, 26, 5), (8, 26, 4), (9, 26, 3), (10, 26, 2),
        (4, 27, 6), (5, 27, 5), (6, 27, 5), (7, 27, 3), (8, 27, 3), (9, 27, 2), (10, 27, 1),
        (4, 28, 4), (5, 28, 4), (6, 28, 3), (7, 28, 2), (8, 28, 1),
    ]:
        put(img, px_x, px_y, wood[sh])

    # Right splayed teak foot (x=20..28, y=23..29)
    right_foot_poly = [(20, 24), (24, 23), (28, 27), (28, 29), (24, 29), (21, 27)]
    draw.polygon(right_foot_poly, fill=wood[0])
    for px_x, px_y, sh in [
        (23, 24, 4), (24, 24, 5),
        (22, 25, 2), (23, 25, 4), (24, 25, 5), (25, 25, 4),
        (22, 26, 2), (23, 26, 3), (24, 26, 4), (25, 26, 5), (26, 26, 4),
        (22, 27, 1), (23, 27, 2), (24, 27, 3), (25, 27, 4), (26, 27, 4), (27, 27, 3),
        (24, 28, 1), (25, 28, 2), (26, 28, 3), (27, 28, 2),
    ]:
        put(img, px_x, px_y, wood[sh])

    # 3. Deep 3/4 cylindrical brass housing (top plane clearly visible y=2..17)
    cx = 16.0
    cy_back = 10.2
    cy_front = 17.8
    rx = 10.2
    ry = 8.4

    drum_mask: set[tuple[int, int]] = set()
    front_mask: set[tuple[int, int]] = set()

    for y in range(1, 29):
        for x in range(5, 28):
            dx = (x - cx) / rx
            dy_f = (y - cy_front) / ry
            dy_b = (y - cy_back) / ry
            in_front = (dx * dx + dy_f * dy_f <= 1.0)
            in_back = (dx * dx + dy_b * dy_b <= 1.0)
            in_bridge = (abs(dx) <= 1.0 and cy_back <= y <= cy_front)
            if in_front:
                front_mask.add((x, y))
            if in_front or in_back or in_bridge:
                drum_mask.add((x, y))

    # Paint top cylindrical brass casing (everything in drum_mask behind front_mask)
    for (x, y) in drum_mask:
        if (x, y) in front_mask:
            continue
        is_outer = (
            (x - 1, y) not in drum_mask
            or (x + 1, y) not in drum_mask
            or (x, y - 1) not in drum_mask
            or (x, y + 1) not in drum_mask
        )
        if is_outer:
            put(img, x, y, yellow[0])
            continue

        nx = (x - cx) / rx
        sag_top = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_seam = 14.0 - ry * sag_top

        if -0.62 <= nx <= -0.22:
            col = yellow[5] if abs(nx + 0.42) < 0.14 else yellow[4]
        elif -0.86 <= nx < -0.62 or -0.22 < nx <= 0.18:
            col = yellow[3]
        elif -1.0 <= nx < -0.86 or 0.18 < nx <= 0.56:
            col = yellow[2]
        else:
            col = yellow[1]

        # Hinged bezel housing seam across the top brass barrel
        if abs(y - y_seam) < 0.55:
            col = yellow[1] if nx < 0.25 else yellow[0]
        elif 0.55 <= (y - y_seam) <= 1.35 and nx < 0.35:
            col = yellow[5] if nx < -0.15 else yellow[4]

        put(img, x, y, col)

    # 4. Front brass porthole bezel
    for (x, y) in front_mask:
        is_drum_edge = (
            (x - 1, y) not in drum_mask
            or (x + 1, y) not in drum_mask
            or (x, y + 1) not in drum_mask
            or (x, y - 1) not in drum_mask
        )
        is_front_top_arc = ((x, y - 1) not in front_mask)
        nx = (x - cx) / rx
        ny = (y - cy_front) / ry

        if is_drum_edge:
            put(img, x, y, yellow[0])
        elif is_front_top_arc:
            # Crisp 3D rim bevel separating top barrel plane from front bezel plane
            put(img, x, y, yellow[1] if nx > 0.3 else yellow[0])
        elif (x, y - 2) not in front_mask and ny < 0:
            put(img, x, y, yellow[5] if nx < 0.05 else (yellow[4] if nx < 0.5 else yellow[2]))
        else:
            light = -0.65 * nx - 0.55 * ny
            if light > 0.38:
                col = yellow[4]
            elif light > 0.02:
                col = yellow[3]
            elif light > -0.35:
                col = yellow[2]
            else:
                col = orange[1] if (nx > 0.45 and ny > 0.35) else yellow[1]
            put(img, x, y, col)

    # Porthole bolts spaced around the front brass bezel (avoiding left hinge at 180 deg)
    for deg in (35, 90, 140, 220, 270, 325):
        rad = math.radians(deg)
        bx = int(round(cx + 8.3 * math.cos(rad)))
        by = int(round(cy_front - 6.8 * math.sin(rad)))
        put(img, bx, by, yellow[5])
        if (bx + 1, by + 1) in front_mask:
            put(img, bx + 1, by + 1, yellow[1])

    # 5. Bulging brass hinge on one side (left side: x=2..7, y=13..21)
    for hy in range(13, 22):
        for hx in range(2, 7):
            if hy in (13, 21):
                if 3 <= hx <= 5:
                    put(img, hx, hy, yellow[0])
            else:
                if hx == 2 or hx == 6:
                    put(img, hx, hy, yellow[0])
                elif hy == 14:
                    # 3/4 top cap of the hinge knuckle
                    put(img, hx, hy, yellow[5] if hx <= 4 else yellow[4])
                elif hy in (16, 19):
                    # Horizontal knuckle pin seams
                    put(img, hx, hy, yellow[1] if hx == 3 else yellow[0])
                else:
                    if hx == 3:
                        put(img, hx, hy, yellow[4])
                    elif hx == 4:
                        put(img, hx, hy, yellow[3])
                    else:
                        put(img, hx, hy, yellow[1])
    # Hinge strap plate fastened onto bezel face
    for hy in range(16, 20):
        put(img, 6, hy, yellow[3] if hy < 18 else yellow[2])
        put(img, 7, hy, yellow[4] if hy == 16 else yellow[1])
    put(img, 6, 15, yellow[0])
    put(img, 6, 20, yellow[0])

    # 6. Recessed inner bezel ring + plain ivory dial + two black hands
    dial_rim_mask: set[tuple[int, int]] = set()
    dial_ivory_mask: set[tuple[int, int]] = set()
    for y in range(11, 25):
        for x in range(8, 25):
            dx_r = (x - cx) / 7.1
            dy_r = (y - cy_front) / 5.9
            if dx_r * dx_r + dy_r * dy_r <= 1.0:
                dial_rim_mask.add((x, y))
            dx_i = (x - cx) / 6.1
            dy_i = (y - cy_front) / 4.9
            if dx_i * dx_i + dy_i * dy_i <= 1.0:
                dial_ivory_mask.add((x, y))

    # Recessed inner brass bevel (inverted lighting: dark top-left overhang, bright bottom-right catch)
    for (x, y) in dial_rim_mask:
        if (x, y) in dial_ivory_mask:
            continue
        nx = (x - cx) / 7.1
        ny = (y - cy_front) / 5.9
        if nx + ny < -0.15:
            put(img, x, y, yellow[0] if (nx < -0.35 or ny < -0.35) else yellow[1])
        elif nx + ny > 0.35:
            put(img, x, y, yellow[5] if (nx > 0.3 and ny > 0.2) else yellow[4])
        else:
            put(img, x, y, yellow[2])

    # Plain ivory dial with soft recessed top-left shadow
    for (x, y) in dial_ivory_mask:
        if (x, y - 1) not in dial_ivory_mask or (x - 1, y) not in dial_ivory_mask:
            put(img, x, y, cream[3])
        elif (x + y) > 36:
            put(img, x, y, cream[5])
        else:
            put(img, x, y, cream[6])

    # Two crisp black hands on the plain ivory dial (center pivot at 16, 18)
    # Long minute hand pointing up (12 o'clock)
    for hy in range(14, 19):
        put(img, 16, hy, kuro[0])
    # Shorter hour hand pointing ~4 o'clock
    put(img, 17, 19, kuro[0])
    put(img, 18, 19, kuro[0])
    put(img, 19, 20, kuro[0])

    return img


def build_treasure_crown_cushion() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    navy = PAL["navy"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    red = PAL["red"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft stepped contact shadow under the square indigo cushion
    for y in range(26, 31):
        for x in range(3, 29):
            dx = (x - 15.5) / 13.2
            dy = (y - 28.0) / 2.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(img, x, y, ink[0] if d2 < 0.68 else pavement[0])

    # 2. Square indigo cushion in strict 3/4 top-down perspective (top plane + plump front face)
    cushion_top: set[tuple[int, int]] = set()
    cushion_front: set[tuple[int, int]] = set()

    for x in range(3, 29):
        t_x = (x - 3.0) / 25.0
        bow_front = 1.6 * math.sin(math.pi * t_x)
        bow_back = 0.8 * math.sin(math.pi * t_x)

        y_back = int(round(14.6 - bow_back))
        y_seam = int(round(22.2 + bow_front))
        y_bot = int(round(27.2 + bow_front))

        for y in range(y_back, y_bot + 1):
            # Subtle perspective taper toward back corners
            t_y = (y - 14.0) / 14.0
            margin = 3.0 + 1.8 * (1.0 - min(max(t_y, 0.0), 1.0))
            if margin - 0.5 <= x <= 31.0 - margin + 0.5:
                if y <= y_seam:
                    cushion_top.add((x, y))
                else:
                    cushion_front.add((x, y))

    # Plump square-pillow corner tufts/ears
    corner_tufts = [
        # Back-left, back-right, front-left, front-right
        [(3, 13), (4, 13), (5, 13), (3, 14), (4, 14), (5, 14), (4, 15)],
        [(26, 13), (27, 13), (28, 13), (26, 14), (27, 14), (28, 14), (27, 15)],
        [(1, 24), (2, 23), (3, 23), (1, 25), (2, 24), (3, 24), (2, 25), (3, 25), (2, 26)],
        [(28, 23), (29, 23), (30, 24), (28, 24), (29, 24), (30, 25), (28, 25), (29, 25), (29, 26)],
    ]
    tuft_pixels: set[tuple[int, int]] = set()
    for grp in corner_tufts:
        for pt in grp:
            tuft_pixels.add(pt)

    full_cushion = cushion_top | cushion_front | tuft_pixels

    # Crooked crown rotated coordinate frame (~12 deg counter-clockwise tilt: left side sits lower)
    cx, cy = 16.8, 18.2
    ang = math.radians(12.0)
    ux, uy = math.cos(ang), -math.sin(ang)
    vx, vy = -math.sin(ang), -math.cos(ang)

    def to_uv(px_x: float, px_y: float) -> tuple[float, float]:
        dx = px_x - cx
        dy = px_y - cy
        return (dx * ux + dy * uy, dx * vx + dy * vy)

    # Shade square indigo cushion
    for (x, y) in full_cushion:
        is_edge = (
            (x - 1, y) not in full_cushion
            or (x + 1, y) not in full_cushion
            or (x, y - 1) not in full_cushion
            or (x, y + 1) not in full_cushion
        )
        if is_edge:
            put(img, x, y, navy[0])
            continue

        if (x, y) in tuft_pixels and (x, y) not in cushion_top and (x, y) not in cushion_front:
            put(img, x, y, navy[4] if x < 16 else navy[3])
            continue

        t_x = min(max((x - 3.0) / 25.0, 0.0), 1.0)
        y_seam = int(round(22.2 + 1.6 * math.sin(math.pi * t_x)))

        u, v = to_uv(x, y)
        # Sunken plush dent under the crooked crown base
        dent_d = (u / 10.6) ** 2 + ((v + 0.3) / 3.5) ** 2

        if y == y_seam:
            # Raised indigo cord piping separating top plane from front face
            if dent_d < 0.92:
                put(img, x, y, navy[2])
            elif x < 13:
                put(img, x, y, navy[5])
            elif x < 21:
                put(img, x, y, navy[4])
            else:
                put(img, x, y, navy[3])
        elif (x, y) in cushion_top:
            if dent_d <= 1.05:
                put(img, x, y, navy[0] if dent_d < 0.72 else navy[1])
            elif dent_d <= 1.38:
                # Puckered plush ridge around the crown indentation
                put(img, x, y, navy[4] if x < 18 else navy[3])
            else:
                if x < 11 and y < 20:
                    put(img, x, y, navy[5] if (5 <= x <= 8 and 16 <= y <= 18) else navy[4])
                elif x < 19:
                    put(img, x, y, navy[3])
                else:
                    put(img, x, y, navy[2])
        else:
            # Front plump vertical face of cushion (shaded darker for 3/4 depth)
            if y == y_seam + 1:
                put(img, x, y, navy[1] if x < 18 else navy[0])
            elif x < 12:
                put(img, x, y, navy[3] if (x < 8 and y < y_seam + 3) else navy[2])
            elif x < 22:
                put(img, x, y, navy[1])
            else:
                put(img, x, y, navy[0] if x > 25 else navy[1])

    # 3. Broad gold crown sitting crooked: back open rim & concave inner gold wall
    back_wall_core: set[tuple[int, int]] = set()
    for y in range(1, 25):
        for x in range(2, 30):
            u, v = to_uv(x, y)
            if abs(u) <= 9.4:
                arc_top = 4.3 + 2.7 * math.sqrt(max(0.0, 1.0 - (u / 9.6) ** 2))
                arc_bot = 0.3 + 2.2 * math.sqrt(max(0.0, 1.0 - (u / 9.2) ** 2))
                if arc_bot <= v <= arc_top:
                    back_wall_core.add((x, y))

    for (x, y) in back_wall_core:
        for nx_p, ny_p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx_p, ny_p) not in back_wall_core:
                put(img, nx_p, ny_p, yellow[0])

    for (x, y) in back_wall_core:
        u, v = to_uv(x, y)
        arc_top = 4.3 + 2.7 * math.sqrt(max(0.0, 1.0 - min(1.0, (u / 9.6) ** 2)))
        # Concave interior wall: top rim lip catches light; inner left wall is shaded, inner right catches light
        if v >= arc_top - 1.05:
            put(img, x, y, yellow[4] if u < 1.5 else yellow[3])
        else:
            if u < -1.5:
                put(img, x, y, yellow[1])
            elif u < 3.5:
                put(img, x, y, orange[2])
            else:
                put(img, x, y, yellow[2])

    # 4. Front broad gold band + strictly THREE tall points above the open rim
    front_core: set[tuple[int, int]] = set()
    for y in range(1, 25):
        for x in range(2, 30):
            u, v = to_uv(x, y)
            # Flared outer boundaries from base (-9.3..+9.3) up to outer point tips (-9.9..+9.9)
            max_u = 9.3 + 0.06 * max(0.0, v)
            if abs(u) > max_u:
                continue

            v_bot = -2.4 * math.sqrt(max(0.0, 1.0 - min(1.0, (u / 9.4) ** 2)))
            if v < v_bot:
                continue

            # Front open rim baseline dipping forward in the two wide valleys
            v_rim = 3.8 - 2.3 * math.sqrt(max(0.0, 1.0 - min(1.0, (u / 9.6) ** 2)))
            v_top = v_rim

            # Point 1: Left tall point (u in [-10.0, -5.8], peak at u=-9.3, v=11.6)
            if u <= -5.8:
                if u >= -9.3:
                    t = (-5.8 - u) / (-5.8 - (-9.3))
                    v_spike = v_rim + t * (11.6 - v_rim)
                else:
                    t = max(0.0, (max_u + u) / max(0.25, max_u - 9.3))
                    v_spike = 4.0 + t * (11.6 - 4.0)
                v_top = max(v_top, v_spike)

            # Point 2: Center tall point (u in [-2.3, +2.3], peak at u=0.0, v=13.0)
            if abs(u) <= 2.3:
                t = 1.0 - abs(u) / 2.3
                v_spike = 1.6 + t * (13.0 - 1.6)
                v_top = max(v_top, v_spike)

            # Point 3: Right tall point (u in [+5.8, +10.0], peak at u=+9.3, v=11.6)
            if u >= 5.8:
                if u <= 9.3:
                    t = (u - 5.8) / (9.3 - 5.8)
                    v_spike = v_rim + t * (11.6 - v_rim)
                else:
                    t = max(0.0, (max_u - u) / max(0.25, max_u - 9.3))
                    v_spike = 4.0 + t * (11.6 - 4.0)
                v_top = max(v_top, v_spike)

            if v <= v_top:
                front_core.add((x, y))

    # Guarantee sharp 1px gold core tips at the 3 peaks before wrapping with 1px dark gold outline
    for tip_u, tip_v in ((-9.3, 11.4), (0.0, 12.8), (9.3, 11.4)):
        tx = int(round(cx + tip_u * ux + tip_v * vx))
        ty = int(round(cy + tip_u * uy + tip_v * vy))
        front_core.add((tx, ty))

    # 1px dark-gold outline (yellow[0]) around the entire front crown piece
    for (x, y) in front_core:
        for nx_p, ny_p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx_p, ny_p) not in front_core:
                put(img, nx_p, ny_p, yellow[0])

    # Shade front gold crown band and the three tall points
    for (x, y) in front_core:
        u, v = to_uv(x, y)
        v_bot = -2.4 * math.sqrt(max(0.0, 1.0 - min(1.0, (u / 9.4) ** 2)))

        if v <= v_bot + 0.95:
            # Raised lower circlet molding
            col = yellow[5] if u < -2.5 else (yellow[4] if u < 3.5 else yellow[2])
        elif v > 3.2 and abs(u) <= 2.5:
            # Faceted center tall spike
            col = yellow[5] if u < -0.35 else (yellow[4] if u < 0.45 else yellow[3])
        elif v > 3.5 and u < -5.5:
            # Faceted left tall spike (catching direct top-left light)
            col = yellow[5] if u < -7.8 else yellow[4]
        elif v > 3.5 and u > 5.5:
            # Faceted right tall spike (inner-left bevel lit, outer-right shaded)
            col = yellow[4] if u < 7.6 else (yellow[2] if u < 8.7 else yellow[1])
        else:
            # Broad cylindrical gold front band
            if -7.2 <= u <= -2.2:
                col = yellow[5] if (-5.8 <= u <= -3.8 and v > 0.2) else yellow[4]
            elif -9.8 <= u < -7.2 or -2.2 < u <= 2.4:
                col = yellow[3]
            elif 2.4 < u <= 6.4:
                col = yellow[2]
            else:
                col = orange[2] if v > 0.0 else yellow[1]

        put(img, x, y, col)

    # 5. Single forward-facing faceted ruby set in the front center below the middle point
    rcx = int(round(cx + 0.0 * ux + 0.7 * vx))
    rcy = int(round(cy + 0.0 * uy + 0.7 * vy))

    ruby_core = [
        (rcx, rcy - 1, red[5]),
        (rcx - 1, rcy - 1, red[4]),
        (rcx - 1, rcy, red[4]),
        (rcx, rcy, red[3]),
        (rcx + 1, rcy, red[2]),
        (rcx, rcy + 1, red[2]),
        (rcx + 1, rcy + 1, red[1]),
    ]
    ruby_coords = {(rx_p, ry_p) for (rx_p, ry_p, _) in ruby_core}

    # Ruby dark setting outline (red[0]) + bright gold bezel glint
    for (rx_p, ry_p) in ruby_coords:
        for nx_p, ny_p in ((rx_p - 1, ry_p), (rx_p + 1, ry_p), (rx_p, ry_p - 1), (rx_p, ry_p + 1)):
            if (nx_p, ny_p) not in ruby_coords:
                put(img, nx_p, ny_p, red[0])
    put(img, rcx - 2, rcy - 1, yellow[5])
    put(img, rcx + 2, rcy + 1, yellow[2])

    for rx_p, ry_p, r_col in ruby_core:
        put(img, rx_p, ry_p, r_col)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-deck-mop-tub", 32, 48, build_deck_mop_tub()),
        ("fa-porthole-clock", 32, 32, build_porthole_clock()),
        ("fa-treasure-crown-cushion", 32, 32, build_treasure_crown_cushion()),
    ]

    for sprite_id, exp_w, exp_h, sprite_img in sprites:
        validate_sprite(sprite_img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()