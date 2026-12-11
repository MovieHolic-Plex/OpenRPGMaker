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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put_px(img, x, y, col)


def vspan(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put_px(img, x, y, col)


def draw_oak_block_small(
    img: Image.Image,
    x0: int,
    x1: int,
    y_top: int,
    y_split: int,
    y_bot: int,
    bias: int = 0,
) -> None:
    wood = PAL["wood"]
    draw = ImageDraw.Draw(img)
    # Top plane
    draw.rectangle([x0, y_top, x1, y_split], fill=wood[max(1, min(6, 5 + bias))], outline=wood[0])
    if x1 - x0 >= 3 and y_split - y_top >= 2:
        hspan(img, x0 + 1, x1 - 1, y_top + 1, wood[max(1, min(6, 6 + bias))])
        hspan(img, x0 + 1, x1 - 1, y_split, wood[max(1, min(6, 6 + bias))])
        if y_split - y_top >= 3:
            for gx in range(x0 + 2, x1 - 1, 3):
                put_px(img, gx, y_top + 2, wood[max(1, min(6, 4 + bias))])
    # Front face
    for y in range(y_split + 1, y_bot):
        for x in range(x0 + 1, x1):
            shade = 3 + bias if x < (x0 + x1) // 2 + 1 else 2 + bias
            if y == y_bot - 1:
                shade -= 1
            put_px(img, x, y, wood[max(1, min(6, shade))])
    vspan(img, x0, y_split, y_bot - 1, wood[0])
    vspan(img, x1, y_split, y_bot - 1, wood[0])
    hspan(img, x0, x1, y_bot, wood[0])
    # End-grain check lines on front face
    if x1 - x0 >= 6 and y_bot - y_split >= 3:
        put_px(img, x0 + 2, y_split + 1, wood[max(1, min(6, 4 + bias))])
        put_px(img, (x0 + x1) // 2, y_split + 2, wood[1])


def draw_giants_sewing_needle() -> Image.Image:
    img = Image.new("RGBA", (48, 16), TRANSPARENT)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows (under low timber block and low needle point)
    hspan(img, 14, 35, 14, ink[0])
    put_px(img, 13, 14, asphalt[1])
    put_px(img, 36, 14, asphalt[1])
    vspan(img, 36, 11, 13, ink[0])
    put_px(img, 37, 12, asphalt[1])
    put_px(img, 37, 13, asphalt[1])
    hspan(img, 41, 44, 13, asphalt[1])
    put_px(img, 43, 13, ink[0])

    # 2. Low timber block in 3/4 top-down view (x=13..35, top=2..8, front=9..13)
    # Top outline & corners
    hspan(img, 14, 34, 2, wood[0])
    vspan(img, 13, 3, 12, wood[0])
    vspan(img, 35, 3, 12, wood[0])
    hspan(img, 14, 34, 13, wood[0])

    # Top plane (y=3..8, 6px deep)
    for y in range(3, 9):
        for x in range(14, 35):
            if y == 3 and x <= 27:
                col = wood[6]
            elif y == 8:
                col = wood[6] if x <= 26 else wood[5]
            else:
                col = wood[5] if (x + y * 2) % 7 != 0 else wood[4]
            put_px(img, x, y, col)
    # Wood grain details on top plane
    hspan(img, 15, 22, 4, cedar[5])
    hspan(img, 25, 32, 4, wood[4])
    hspan(img, 16, 23, 6, wood[4])
    hspan(img, 27, 33, 5, wood[6])

    # Front vertical face (y=9..12, 4px tall)
    for y in range(9, 13):
        for x in range(14, 35):
            if y == 12 or x >= 31:
                col = wood[2]
            elif x <= 20 and y == 9:
                col = wood[4]
            else:
                col = wood[3]
            put_px(img, x, y, col)
    # Timber grain cracks and end checks on front face
    hspan(img, 16, 20, 10, wood[2])
    hspan(img, 24, 29, 11, wood[1])
    put_px(img, 22, 9, wood[1])
    put_px(img, 22, 10, wood[2])
    put_px(img, 32, 10, wood[1])
    put_px(img, 33, 12, wood[1])

    # 3. Build diagonal needle cross-sections (x=2..45)
    spans: dict[int, tuple[int, int]] = {
        2: (3, 7),
        3: (2, 8),
        4: (1, 9),
        5: (1, 9),
        6: (1, 9),
        7: (1, 9),
        8: (2, 10),
        9: (2, 10),
        10: (2, 10),
        11: (2, 10),
        12: (3, 10),
        13: (3, 10),
    }
    for x in range(14, 18):
        spans[x] = (4, 10)
    for x in range(18, 24):
        spans[x] = (5, 10)
    for x in range(24, 30):
        spans[x] = (6, 11)
    for x in range(30, 35):
        spans[x] = (7, 11)
    for x in range(35, 39):
        spans[x] = (8, 11)
    for x in range(39, 42):
        spans[x] = (9, 11)
    for x in range(42, 45):
        spans[x] = (10, 12)
    spans[45] = (11, 11)

    # Cast contact shadow of forearm-thick needle directly onto the timber block
    for x, (_, yb) in spans.items():
        if 14 <= x <= 34:
            for sy in (yb + 1, yb + 2):
                if 3 <= sy <= 8:
                    put_px(img, x, sy, wood[2] if sy == yb + 1 else wood[3])
                elif 9 <= sy <= 12:
                    put_px(img, x, sy, wood[1] if sy == yb + 1 else wood[2])

    # Draw the solid forearm-thick steel needle body with bright bevel down near edge
    for x, (yt, yb) in spans.items():
        h = yb - yt + 1
        if h == 1:
            put_px(img, x, yt, steel[0])
        elif h == 3:
            put_px(img, x, yt, steel[0])
            put_px(img, x, yt + 1, steel[5] if x == 44 else steel[6])
            put_px(img, x, yb, steel[0])
        elif h == 4:
            put_px(img, x, yt, steel[0])
            put_px(img, x, yt + 1, steel[6])
            put_px(img, x, yt + 2, steel[2])
            put_px(img, x, yb, steel[0])
        elif h == 5:
            put_px(img, x, yt, steel[0])
            if x == 2:
                # Rounded butt end cap
                vspan(img, x, yt, yb, steel[0])
            else:
                put_px(img, x, yt + 1, steel[5])
                put_px(img, x, yt + 2, steel[6])
                put_px(img, x, yt + 3, steel[2])
                put_px(img, x, yb, steel[0])
        else:
            # Thick shaft and broad eye-head (h >= 6)
            put_px(img, x, yt, steel[0])
            put_px(img, x, yt + 1, steel[5])
            for y in range(yt + 2, yb - 2):
                # Subtle forged sheen along upper crown
                col = steel[5] if (y == yt + 2 and (x % 5 in (0, 1))) else steel[4]
                put_px(img, x, y, col)
            # Bright bevel running continuously down the near edge of top surface
            put_px(img, x, yb - 2, steel[6])
            # Shaded front vertical thickness face
            put_px(img, x, yb - 1, steel[3] if x <= 11 else steel[2])
            put_px(img, x, yb, steel[0])

    # Round off left butt-end bevel smoothly at x=3
    put_px(img, 3, 3, steel[5])
    put_px(img, 3, 4, steel[4])
    put_px(img, 3, 5, steel[4])
    put_px(img, 3, 6, steel[6])
    put_px(img, 3, 7, steel[3])

    # 4. Carve the large oblong threading hole at the broad end (x=4..11)
    # Left & right inner eye outline caps
    put_px(img, 4, 4, steel[0])
    put_px(img, 4, 5, steel[0])
    put_px(img, 11, 5, steel[0])
    put_px(img, 11, 6, steel[0])

    # Oblong slot: 3D inner back steel wall above actual through-hole transparency
    for x in (5, 6):
        put_px(img, x, 3, steel[0])
        put_px(img, x, 4, steel[1])
        put_px(img, x, 5, TRANSPARENT)
        put_px(img, x, 6, steel[0])
        put_px(img, x, 7, steel[6])

    for x in (7, 8):
        put_px(img, x, 3, steel[0])
        put_px(img, x, 4, steel[1])
        put_px(img, x, 5, TRANSPARENT)
        put_px(img, x, 6, TRANSPARENT)
        put_px(img, x, 7, steel[0])
        put_px(img, x, 8, steel[6])

    for x in (9, 10):
        put_px(img, x, 4, steel[0])
        put_px(img, x, 5, steel[1])
        put_px(img, x, 6, TRANSPARENT)
        put_px(img, x, 7, steel[0])
        put_px(img, x, 8, steel[6])

    return img


def draw_iron_bathtub_blank() -> Image.Image:
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    ibushi = PAL["ibushi"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows & clearance shadow beneath suspended center rim
    hspan(img, 2, 8, 22, ink[0])
    put_px(img, 1, 22, asphalt[1])
    hspan(img, 39, 45, 22, ink[0])
    put_px(img, 46, 22, asphalt[1])

    hspan(img, 9, 16, 29, ink[0])
    put_px(img, 8, 29, asphalt[1])
    put_px(img, 17, 29, asphalt[1])

    hspan(img, 31, 38, 29, ink[0])
    put_px(img, 30, 29, asphalt[1])
    put_px(img, 39, 29, asphalt[1])

    # Deep shadow under suspended center rim span between the front oak blocks
    hspan(img, 17, 30, 26, ink[0])
    hspan(img, 18, 29, 27, asphalt[1])

    # 2. Four oak support blocks (outer left/right blocks + front-left/front-right blocks)
    draw_oak_block_small(img, 1, 8, 16, 18, 21, bias=0)
    draw_oak_block_small(img, 39, 46, 16, 18, 21, bias=-1)
    draw_oak_block_small(img, 8, 16, 22, 25, 28, bias=0)
    draw_oak_block_small(img, 31, 39, 22, 25, 28, bias=-1)

    # 3. Compute 3D rim-down oval iron bathtub silhouette & component masks
    w, h = 48, 32
    cx = 23.5

    def in_ellipse(x: float, y: float, cy: float, rx: float, ry: float) -> bool:
        return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0

    in_wall = [[False] * w for _ in range(h)]
    in_rim = [[False] * w for _ in range(h)]
    in_tub = [[False] * w for _ in range(h)]

    steps = 28
    for y in range(h):
        for x in range(w):
            # Tapered tub basin wall from underside crown (cy=8.5) down to rim base (cy=17.0)
            wall_hit = False
            for s in range(steps + 1):
                t = s / steps
                cy_t = 8.5 + t * (17.0 - 8.5)
                rx_t = 16.5 + (t ** 0.85) * (19.0 - 16.5)
                ry_t = 5.6 + (t ** 0.85) * (6.6 - 5.6)
                if in_ellipse(x, y, cy_t, rx_t, ry_t):
                    wall_hit = True
                    break
            # Outward-flared bottom rim flange (resting rim-down on the oak blocks)
            rim_hit = False
            for s in range(10):
                cy_r = 16.8 + (s / 9.0) * (18.4 - 16.8)
                if in_ellipse(x, y, cy_r, 20.7, 7.3):
                    rim_hit = True
                    break

            in_wall[y][x] = wall_hit
            in_rim[y][x] = rim_hit
            in_tub[y][x] = wall_hit or rim_hit

    # Contact shadow of tub rim onto exposed oak block top surfaces
    for y in range(16, 27):
        for x in range(1, 47):
            if not in_tub[y][x] and y > 0 and in_tub[y - 1][x]:
                cur = img.getpixel((x, y))
                if cur in PAL["wood"][2:]:
                    put_px(img, x, y, PAL["wood"][1])

    # 4. Shade tub interior and crisp material-ramp outline (ibushi[0])
    random.seed(2026)
    pit_map = {(random.randint(5, 42), random.randint(5, 24)): random.choice((-1, 1)) for _ in range(42)}

    for y in range(h):
        for x in range(w):
            if not in_tub[y][x]:
                continue

            # Outer silhouette outline check (4-neighborhood)
            is_outline = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + dx, y + dy
                if not (0 <= nx_i < w and 0 <= ny_i < h) or not in_tub[ny_i][nx_i]:
                    is_outline = True
                    break
            if is_outline:
                put_px(img, x, y, ibushi[0])
                continue

            # Normalized coordinates relative to top underside plane
            d_top = math.sqrt(((x - cx) / 16.0) ** 2 + ((y - 8.5) / 5.15) ** 2)
            nx = (x - cx) / 19.5

            # Check if pixel belongs to the outward-flared rim flange
            if in_rim[y][x] and not in_wall[y][x]:
                # Top shelf of flared rim vs vertical lower edge of rim
                if y - 1 >= 0 and not (in_rim[y - 1][x] and not in_wall[y - 1][x]):
                    if nx < -0.25:
                        idx = 6
                    elif nx < 0.25:
                        idx = 5
                    elif nx < 0.65:
                        idx = 4
                    else:
                        idx = 2
                else:
                    if nx < -0.2:
                        idx = 3
                    elif nx < 0.4:
                        idx = 2
                    else:
                        idx = 1
                put_px(img, x, y, ibushi[idx])
                continue

            if d_top <= 1.0:
                # Broad flat-ish gray underside (top plane)
                diag = (x - cx) * 0.45 + (y - 8.5) * 1.15
                if d_top > 0.86 and (y < 8.5 or x < cx - 4):
                    idx = 6 if diag < -2.0 else 5
                elif diag < -3.2:
                    idx = 5
                elif diag < 4.5:
                    idx = 4
                else:
                    idx = 3
                idx = max(2, min(6, idx + pit_map.get((x, y), 0)))
                put_px(img, x, y, ibushi[idx])
            elif d_top <= 1.18 and y >= 8:
                # Rounded cast-iron shoulder transitioning from flat underside to side wall
                if nx < -0.15:
                    idx = 6
                elif nx < 0.30:
                    idx = 5
                elif nx < 0.68:
                    idx = 3
                else:
                    idx = 2
                put_px(img, x, y, ibushi[idx])
            else:
                # Sloping curved cast-iron front & side walls
                if nx < -0.58:
                    idx = 5
                elif nx < -0.12:
                    idx = 4
                elif nx < 0.35:
                    idx = 3
                elif nx < 0.72:
                    idx = 2
                else:
                    idx = 1

                # Ambient occlusion crease right above the outward-flared rim shelf
                if y + 1 < h and in_rim[y + 1][x] and not in_wall[y + 1][x]:
                    idx = max(1, idx - 1)
                else:
                    idx = max(1, min(6, idx + pit_map.get((x, y), 0)))

                # Subtle unfinished mold parting seam down center of front wall
                if x == 23 and 15 <= y <= 22:
                    idx = min(6, idx + 1)
                elif x == 24 and 15 <= y <= 22:
                    idx = max(1, idx - 1)

                put_px(img, x, y, ibushi[idx])

    # 5. Four raised square mounting pads on the broad gray underside where feet will go
    pads = [
        (14, 4),   # Back-left mounting pad
        (29, 4),   # Back-right mounting pad
        (13, 9),   # Front-left mounting pad
        (30, 9),   # Front-right mounting pad
    ]
    for px, py in pads:
        # 5x3 foreshortened square top face + 1px dark front step thickness
        # Cast drop shadow on right side of pad onto underside
        for sy in range(py + 1, py + 4):
            if in_tub[sy][px + 5]:
                put_px(img, px + 5, sy, ibushi[2])

        # Bright top-left machined edges of square pad
        put_px(img, px, py, ibushi[7])
        hspan(img, px + 1, px + 4, py, ibushi[6])
        vspan(img, px, py + 1, py + 2, ibushi[6])

        # Flat pad top face
        for iy in range(py + 1, py + 3):
            for ix in range(px + 1, px + 4):
                put_px(img, ix, iy, ibushi[5])

        # Shaded right edge of pad top
        vspan(img, px + 4, py + 1, py + 2, ibushi[3])

        # Center dark bolt/locating hole on each mounting pad
        put_px(img, px + 2, py + 1, ibushi[0])
        put_px(img, px + 2, py + 2, ibushi[3])

        # Dark 1px front vertical step of the square mounting boss
        hspan(img, px, px + 3, py + 3, ibushi[1])
        put_px(img, px + 4, py + 3, ibushi[0])

    return img


def stamp_copper_u_handle(
    img: Image.Image,
    x0: int,
    y_top: int,
    y_base: int,
    depth_bias: int = 0,
) -> None:
    orange = PAL["orange"]
    wood = PAL["wood"]

    def c(idx: int) -> tuple[int, int, int, int]:
        if idx == 0:
            return orange[0]
        return orange[max(1, min(5, idx + depth_bias))]

    # Hand-tuned 16px-wide, 4px-thick upside-down U-bend template (dy = 0..6)
    arch_rows = [
        "....OOOOOOOO....",
        "..OOHHHLLLMMOO..",
        ".OHHLLMMMDDDMMO.",
        ".OHLMOOOOOOMLDO.",
        "OHLMO......OLMDO",
        "OHLO........OLDO",
        "OLMO........OMDO",
    ]
    token_idx = {"O": 0, "H": 5, "L": 4, "M": 3, "D": 2, "S": 1}

    for dy, row in enumerate(arch_rows):
        y = y_top + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(img, x0 + dx, y, c(token_idx[ch]))

    # Straight thick copper legs descending from dy=7 down into oak block sockets
    for y in range(y_top + 7, y_base):
        near_socket = y >= y_base - 2
        # Left leg (dx = 0..3)
        put_px(img, x0 + 0, y, orange[0])
        put_px(img, x0 + 1, y, c(3 if near_socket else 4))
        put_px(img, x0 + 2, y, c(2 if near_socket else 3))
        put_px(img, x0 + 3, y, orange[0])

        # Right leg (dx = 12..15)
        put_px(img, x0 + 12, y, orange[0])
        put_px(img, x0 + 13, y, c(2 if near_socket else 3))
        put_px(img, x0 + 14, y, c(1 if near_socket else 2))
        put_px(img, x0 + 15, y, orange[0])

    # Socket entry into oak block top plane + small cast shadow to the right
    for leg_dx in (0, 12):
        lx = x0 + leg_dx
        put_px(img, lx + 0, y_base, wood[1])
        put_px(img, lx + 1, y_base, orange[0])
        put_px(img, lx + 2, y_base, orange[0])
        put_px(img, lx + 3, y_base, wood[1])
        if lx + 4 <= 29:
            put_px(img, lx + 4, y_base, wood[2])
            if y_base - 1 >= 18:
                cur = img.getpixel((lx + 4, y_base - 1))
                if cur in wood[3:]:
                    put_px(img, lx + 4, y_base - 1, wood[2])


def draw_bucket_handle_stock() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under the low oak block
    hspan(img, 2, 29, 30, ink[0])
    put_px(img, 1, 30, asphalt[1])
    put_px(img, 30, 30, asphalt[1])

    # 2. Low oak block (x=1..30, top plane y=17..22, front face y=23..29)
    hspan(img, 2, 29, 17, wood[0])
    vspan(img, 1, 18, 28, wood[0])
    vspan(img, 30, 18, 28, wood[0])
    hspan(img, 2, 29, 29, wood[0])

    # Oak top plane (y=18..22, 5px interior + back outline = 6px top depth)
    for y in range(18, 23):
        for x in range(2, 30):
            if y == 18 and x <= 21:
                col = wood[6]
            elif y == 22:
                col = wood[6] if x <= 22 else wood[5]
            else:
                col = wood[5] if (x + y) % 6 != 0 else wood[4]
            put_px(img, x, y, col)
    hspan(img, 3, 11, 19, cedar[5])
    hspan(img, 18, 26, 21, wood[4])

    # Lower oak front face visible below the iron strap (y=27..28)
    for x in range(2, 30):
        put_px(img, x, 27, wood[1] if x >= 22 else wood[2])
        put_px(img, x, 28, wood[2] if x >= 20 else wood[3])
    put_px(img, 8, 28, wood[2])
    put_px(img, 16, 28, wood[1])
    put_px(img, 24, 28, wood[1])

    # 3. Iron strap bolted across the front of the oak block (y=23..26, x=1..30)
    hspan(img, 1, 30, 23, steel[0])
    hspan(img, 1, 30, 26, steel[0])
    vspan(img, 1, 23, 26, steel[0])
    vspan(img, 30, 23, 26, steel[0])

    for x in range(2, 30):
        # Top-lit bevel of iron strap at y=24, forged iron front at y=25
        put_px(img, x, 24, steel[5] if x <= 21 else steel[4])
        put_px(img, x, 25, steel[3] if x <= 18 else steel[2])

    # Raised iron rivets / bolts securing the strap across the front
    for bx in (4, 11, 19, 26):
        put_px(img, bx, 24, steel[6])
        put_px(img, bx + 1, 24, steel[3])
        put_px(img, bx, 25, steel[4])
        put_px(img, bx + 1, 25, steel[1])

    # 4. Three thick U-shaped copper bucket handles standing upside down (back-to-front)
    # Handle 1: Back-right, tallest curve
    stamp_copper_u_handle(img, x0=13, y_top=1, y_base=19, depth_bias=-1)
    # Handle 2: Middle, mid-height curve
    stamp_copper_u_handle(img, x0=8, y_top=4, y_base=20, depth_bias=0)
    # Handle 3: Front-left, nearest curve rising directly behind the front iron strap
    stamp_copper_u_handle(img, x0=3, y_top=7, y_base=21, depth_bias=0)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-sewing-needle", (48, 16), draw_giants_sewing_needle()),
        ("fa-iron-bathtub-blank", (48, 32), draw_iron_bathtub_blank()),
        ("fa-bucket-handle-stock", (32, 32), draw_bucket_handle_stock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()