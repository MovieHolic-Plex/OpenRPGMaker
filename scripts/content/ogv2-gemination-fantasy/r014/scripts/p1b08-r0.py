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


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def fill_ellipse_mask(w: int, h: int, cx: float, cy: float, rx: float, ry: float) -> set[tuple[int, int]]:
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_sailmakers_bench() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    red = PAL["red"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadow on ground under legs, stretcher, and draped corner
    draw.ellipse([3, 25, 13, 29], fill=ink[1])
    draw.ellipse([34, 25, 45, 29], fill=ink[1])
    draw.rectangle([9, 26, 39, 29], fill=ink[1])
    draw.ellipse([17, 27, 30, 30], fill=ink[1])
    draw.ellipse([5, 26, 12, 28], fill=ink[0])
    draw.ellipse([36, 26, 43, 28], fill=ink[0])
    draw.rectangle([12, 27, 36, 28], fill=ink[0])
    draw.ellipse([19, 28, 28, 30], fill=ink[0])

    # 2. Back legs (3/4 splay) & low wooden stretcher rail
    for bx0 in (4, 40):
        draw.rectangle([bx0, 19, bx0 + 3, 26], fill=wood[1])
        vline(img, bx0, 19, 26, wood[0])
        vline(img, bx0 + 3, 19, 26, wood[0])
        hline(img, bx0, bx0 + 3, 26, wood[0])
        vline(img, bx0 + 1, 20, 25, wood[2])

    # Stretcher crossbar connecting left & right leg assemblies
    hline(img, 9, 38, 23, wood[0])
    for x in range(9, 39):
        put_px(img, x, 24, wood[3] if x < 18 else (wood[2] if x < 31 else wood[1]))
    hline(img, 9, 38, 25, wood[0])

    # 3. Front stout teak legs
    # Front-left leg (x=6..10, y=20..28)
    for y in range(20, 29):
        put_px(img, 6, y, wood[0])
        put_px(img, 7, y, wood[4] if y < 27 else wood[3])
        put_px(img, 8, y, wood[3])
        put_px(img, 9, y, wood[2])
        put_px(img, 10, y, wood[0])
    hline(img, 7, 9, 28, wood[0])

    # Front-right leg (x=37..41, y=20..28)
    for y in range(20, 29):
        put_px(img, 37, y, wood[0])
        put_px(img, 38, y, wood[3] if y < 26 else wood[2])
        put_px(img, 39, y, wood[2])
        put_px(img, 40, y, wood[1])
        put_px(img, 41, y, wood[0])
    hline(img, 38, 40, 28, wood[0])

    # 4. Teak bench slab: top plane (y=9..17) + front apron/plank thickness (y=18..21)
    # Outline silhouette
    hline(img, 5, 42, 9, wood[0])
    hline(img, 4, 43, 21, wood[0])
    vline(img, 3, 11, 20, wood[0])
    vline(img, 44, 11, 20, wood[0])
    put_px(img, 4, 10, wood[0])
    put_px(img, 43, 10, wood[0])

    # Top plane fill (y=10..17, x=4..43)
    for y in range(10, 18):
        for x in range(4, 44):
            if (x == 4 or x == 43) and y == 10:
                continue
            # Top-left lighting across warm golden teak
            if y == 10 and x < 36:
                c = wood[6]
            elif x == 4 and y < 17:
                c = wood[6] if y < 14 else wood[5]
            elif x == 43:
                c = wood[2]
            else:
                val = (x - 4) * 0.65 + (y - 10) * 1.1
                if val < 11:
                    c = wood[5]
                elif val < 24:
                    c = wood[4]
                else:
                    c = wood[3]
            put_px(img, x, y, c)

    # Plank seam and wood grain across top plane
    for x in range(5, 43):
        put_px(img, x, 13, wood[3] if x < 24 else wood[2])
        if x % 5 != 0 and x < 35:
            put_px(img, x, 14, wood[5] if x < 20 else wood[4])
    hline(img, 6, 10, 11, wood[6])
    hline(img, 5, 9, 15, wood[5])
    hline(img, 35, 41, 16, wood[3])

    # Mortise tenon pegs on left and right ends
    for px_x, px_y in ((7, 11), (7, 15), (40, 11), (40, 16)):
        put_px(img, px_x, px_y, wood[2])
        put_px(img, px_x + 1, px_y, wood[5] if px_x < 20 else wood[4])

    # Sailmaker's carved tool recess & fid holes on exposed right teak end
    draw.rectangle([36, 11, 40, 15], fill=wood[2])
    hline(img, 36, 40, 11, wood[1])
    vline(img, 36, 11, 15, wood[1])
    hline(img, 37, 40, 15, wood[4])
    vline(img, 40, 12, 15, wood[4])
    put_px(img, 34, 12, wood[0])
    put_px(img, 34, 15, wood[0])

    # Front edge bevel & thick bench apron (y=17..20)
    for x in range(4, 44):
        # Front lip of top surface
        put_px(img, x, 17, wood[5] if x < 18 else (wood[4] if x < 34 else wood[3]))
        # Vertical plank thickness
        put_px(img, x, 18, wood[3] if x < 22 else wood[2])
        put_px(img, x, 19, wood[2] if x < 28 else wood[1])
        put_px(img, x, 20, wood[1])

    # Cast shadow of cloth roll and draped sheet onto teak bench
    for y in range(11, 18):
        put_px(img, 11, y, wood[2])
        put_px(img, 34, y, wood[2])
        put_px(img, 35, y, wood[2] if y < 15 else wood[3])
    for y in range(18, 21):
        put_px(img, 12, y, wood[1])
        put_px(img, 34, y, wood[1])
        put_px(img, 35, y, wood[1])

    # 5. Unrolled ivory sailcloth sheet on bench top + corner draped over front
    # Top flat portion flowing forward from under the roll (y=11..17, x=12..33)
    for y in range(11, 18):
        x_l = 12
        x_r = 33
        put_px(img, x_l, y, cream[0])
        put_px(img, x_r, y, cream[0])
        for x in range(x_l + 1, x_r):
            if y == 17:
                # Crisp fold crest catching top-left light over the bench edge
                c = cream[6] if x < 26 else cream[5]
            elif y <= 12:
                # Tucked slightly into shadow under the roll
                c = cream[3] if x < 24 else cream[2]
            else:
                # Gentle cloth ripple across bench top
                wave = (x + y) % 7
                if x < 21:
                    c = cream[6] if wave in (1, 2) else cream[5]
                elif x < 28:
                    c = cream[5] if wave in (0, 1) else cream[4]
                else:
                    c = cream[3]
            put_px(img, x, y, c)

    # Hanging triangular corner drape over the front (y=18..29)
    # Tapers from x=12..33 at y=18 down to corner vertex x=23 at y=29
    for y in range(18, 30):
        dy = y - 18
        x_l = 12 + dy
        x_r = 33 - (dy * 10) // 11
        if x_l > x_r:
            continue

        for x in range(x_l, x_r + 1):
            is_edge = (x == x_l or x == x_r or y == 29)
            # Determine if inside the broad red triangular corner patch (y >= 21)
            patch_top = 21 if 19 <= x <= 27 else 21
            in_patch = (y >= patch_top)

            if not in_patch:
                if is_edge:
                    c = cream[0]
                else:
                    # Soft vertical drape folds in ivory sailcloth (y=18..20)
                    rel = (x - x_l) / max(1, (x_r - x_l))
                    if y == 18:
                        c = cream[5] if rel < 0.55 else cream[4]
                    else:
                        if rel < 0.25:
                            c = cream[5]
                        elif rel < 0.48:
                            c = cream[4]
                        elif rel < 0.68:
                            c = cream[5] if rel < 0.58 else cream[3]
                        else:
                            c = cream[2]
                put_px(img, x, y, c)
            else:
                # Broad red triangular reinforcement patch on the hanging corner
                if is_edge or y == patch_top:
                    if y == patch_top and not is_edge:
                        # Stitched top seam of red patch
                        c = red[0] if x % 2 == 0 else red[1]
                    else:
                        c = red[0]
                else:
                    rel = (x - x_l) / max(1, (x_r - x_l))
                    if rel < 0.28:
                        c = red[4] if y < 25 else red[3]
                    elif rel < 0.52:
                        c = red[3]
                    elif rel < 0.72:
                        c = red[4] if (rel < 0.62 and y < 25) else red[2]
                    else:
                        c = red[1]
                put_px(img, x, y, c)

    # Extra highlight & stitch detail on red triangular patch + brass corner cringle
    put_px(img, 18, 22, red[5])
    put_px(img, 19, 22, red[5])
    put_px(img, 19, 23, red[4])
    for sx in range(17, 30, 2):
        put_px(img, sx, 20, cream[3] if sx < 25 else cream[2])
    # Brass corner grommet/cringle near vertex
    put_px(img, 23, 27, yellow[4])
    put_px(img, 23, 28, yellow[1])

    # 6. Fat cylindrical roll of ivory sailcloth resting diagonally across the teak bench
    # Runs from front-left spiral end (x=9, cy=8.2) across to back-right end (x=34, cy=5.8)
    r_y = 3.8
    for x in range(10, 35):
        t = (x - 10) / 24.0
        cy = 8.2 - 2.4 * t
        y_top = int(math.floor(cy - r_y + 0.3))
        y_bot = int(math.ceil(cy + r_y - 0.3))
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot:
                c = cream[0]
            elif x == 34:
                c = cream[0]
            elif x == 33 and (y <= y_top + 1 or y >= y_bot - 1):
                c = cream[0]
            else:
                norm = (y - cy) / r_y  # -1 at top, +1 at bottom
                if x >= 33:
                    c = cream[2] if norm > 0 else cream[3]
                elif norm < -0.55:
                    c = cream[5]
                elif norm < -0.10:
                    c = cream[6] if (x + y) % 6 != 0 else cream[5]
                elif norm < 0.30:
                    c = cream[5] if x < 26 else cream[4]
                elif norm < 0.65:
                    c = cream[4] if x < 22 else cream[3]
                else:
                    c = cream[2] if x < 24 else cream[1]
            put_px(img, x, y, c)

    # Left elliptical end-cap showing the tightly wound canvas spiral (cx=9.5, cy=8.2, rx=2.6, ry=3.9)
    end_pts = fill_ellipse_mask(w, h, 9.5, 8.2, 2.7, 3.9)
    for (x, y) in end_pts:
        is_border = any((x + dx, y + dy) not in end_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            put_px(img, x, y, cream[0])
        else:
            put_px(img, x, y, cream[5] if (x <= 9 and y <= 8) else cream[4])

    # Crisp spiral coil detail inside the roll end-cap
    put_px(img, 9, 8, cream[0])
    put_px(img, 10, 8, cream[1])
    put_px(img, 10, 7, cream[2])
    put_px(img, 9, 6, cream[2])
    put_px(img, 8, 7, cream[2])
    put_px(img, 8, 9, cream[1])
    put_px(img, 9, 10, cream[1])
    put_px(img, 11, 9, cream[2])
    put_px(img, 9, 7, cream[5])
    put_px(img, 10, 9, cream[4])

    return img


def draw_diving_bell() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = PAL["ink"]
    steel = PAL["steel"]
    copper = PAL["aka"]
    brass = PAL["yellow"]
    green = PAL["green"]

    cx = 15.5

    # 1. Soft opaque contact shadow beneath flared iron rim
    for (x, y) in fill_ellipse_mask(w, h, 16.0, 42.0, 14.2, 4.3):
        put_px(img, x, y, ink[1])
    for (x, y) in fill_ellipse_mask(w, h, 16.0, 41.8, 12.6, 3.4):
        put_px(img, x, y, ink[0])

    # 2. Flared cast-iron bottom rim (y=33..44)
    # Built as a frustum flare from collar ellipse (cy=34.5, rx=11.6, ry=2.6)
    # to wide base skirt ellipse (cy=39.6, rx=13.6, ry=4.0) + 1.5px vertical lip
    rim_pts: dict[tuple[int, int], str] = {}
    for y in range(32, 46):
        for x in range(w):
            dx = x - cx
            # Check vertical outer lip of base flange
            in_lip = False
            for ly in (39.6, 40.4, 41.0):
                if (dx / 13.6) ** 2 + ((y - ly) / 3.9) ** 2 <= 1.0:
                    in_lip = True
                    break
            # Check sloped flare frustum
            in_flare = False
            for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
                ecy = 34.5 + t * (39.6 - 34.5)
                erx = 11.6 + t * (13.6 - 11.6)
                ery = 2.6 + t * (3.9 - 2.6)
                if (dx / erx) ** 2 + ((y - ecy) / ery) ** 2 <= 1.0:
                    in_flare = True
                    break
            if in_flare:
                rim_pts[(x, y)] = "flare"
            elif in_lip:
                rim_pts[(x, y)] = "lip"

    for (x, y), part in rim_pts.items():
        is_border = any((x + ox, y + oy) not in rim_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            put_px(img, x, y, steel[0])
        else:
            # Check if on the lower vertical lip edge
            below_in = (x, y + 2) in rim_pts
            nx = (x - cx) / 13.5  # -1 left, +1 right
            if not below_in or part == "lip":
                # Darker vertical lip of the iron flange
                if nx < -0.35:
                    c = steel[3]
                elif nx < 0.25:
                    c = steel[2]
                else:
                    c = steel[1]
            else:
                # Angled top flare surface catching top-left light
                if nx < -0.55:
                    c = steel[4]
                elif nx < -0.15:
                    c = steel[5]
                elif nx < 0.25:
                    c = steel[3]
                elif nx < 0.60:
                    c = steel[2]
                else:
                    c = steel[1]
            put_px(img, x, y, c)

    # 3. Copper diving bell dome (top plane) & cylindrical-tapered front hull
    hull_pts = set()
    for y in range(8, 38):
        for x in range(w):
            dx = abs(x - cx)
            if y < 16:
                # Upper rounded crown/dome profile
                dy_top = (16.0 - y) / 8.0
                half_w = 10.6 * math.sqrt(max(0.0, 1.0 - dy_top * dy_top * 0.72))
                if y == 8:
                    half_w = 4.6
                if dx <= half_w:
                    hull_pts.add((x, y))
            else:
                # Slight downward bell flare from half_w=10.6 at y=16 to 11.4 at y=34
                t = min(1.0, (y - 16.0) / 18.0)
                half_w = 10.6 + 0.85 * t
                # Bottom boundary follows the 3/4 collar ellipse (cy=34.3, ry=2.6)
                y_bottom_curve = 34.3 + 2.6 * math.sqrt(max(0.0, 1.0 - (dx / 11.5) ** 2))
                if dx <= half_w and y <= y_bottom_curve:
                    hull_pts.add((x, y))

    for (x, y) in hull_pts:
        is_left_right_edge = ((x - 1, y) not in hull_pts) or ((x + 1, y) not in hull_pts)
        is_top_edge = (x, y - 1) not in hull_pts
        is_bot_edge = (x, y + 1) not in hull_pts

        if is_left_right_edge or is_top_edge or is_bot_edge:
            put_px(img, x, y, copper[0])
            continue

        dx = x - cx
        nx = dx / 11.2  # -1..+1
        # 3/4 perspective shoulder seam separating visible top dome from front wall
        y_shoulder = 17.2 + 3.1 * math.sqrt(max(0.0, 1.0 - min(1.0, (dx / 10.6) ** 2)))

        if y < y_shoulder - 0.5:
            # Top dome plane (about 34% of bell height), brightly lit from top-left
            dist_hl = math.hypot((x - 10.8) / 4.8, (y - 13.0) / 3.2)
            if dist_hl < 0.65:
                c = copper[7]
            elif dist_hl < 1.25:
                c = copper[6]
            elif dist_hl < 2.0:
                c = copper[5]
            elif nx < 0.35:
                c = copper[4]
            elif nx < 0.72:
                c = copper[3]
            else:
                c = copper[2]
        elif abs(y - y_shoulder) <= 0.55:
            # Riveted shoulder seam ring
            c = copper[2] if nx < 0.2 else copper[1]
        else:
            # Front cylindrical copper wall with metallic specular band & bounce light
            if nx < -0.78:
                c = copper[3]
            elif nx < -0.58:
                c = copper[5]
            elif nx < -0.34:
                c = copper[7] if (-0.48 <= nx <= -0.40 and y < 32) else copper[6]
            elif nx < 0.02:
                c = copper[5]
            elif nx < 0.34:
                c = copper[4]
            elif nx < 0.62:
                c = copper[3] if nx < 0.48 else copper[2]
            else:
                c = copper[1]

            # Subtle vertical copper plate seams on left and right flanks
            if x == 8 and (y % 2 == 0):
                c = copper[4]
            elif x == 23:
                c = copper[1]

        put_px(img, x, y, c)

    # Radial dome panel seams & copper rivets along shoulder seam + iron collar rivets
    for y in range(11, 18):
        put_px(img, 8, y, copper[4] if y < 15 else copper[3])
        put_px(img, 23, y, copper[2] if y < 15 else copper[1])
    for rx in (7, 10, 13, 18, 21, 24):
        sy = int(round(17.2 + 3.1 * math.sqrt(max(0.0, 1.0 - ((rx - cx) / 10.6) ** 2))))
        put_px(img, rx, sy - 1, copper[7] if rx < 16 else copper[5])
        put_px(img, rx, sy, copper[1])

    # Iron rivets around the flared base collar
    for rx in (6, 10, 14, 18, 22, 25):
        cy_r = int(round(35.3 + 2.5 * math.sqrt(max(0.0, 1.0 - ((rx - cx) / 11.8) ** 2))))
        put_px(img, rx, cy_r, steel[6] if rx < 16 else steel[4])
        put_px(img, rx, cy_r + 1, steel[1])

    # 4. Heavy forged iron lifting loop & bolted crown flange on top (y=2..12)
    flange_pts = fill_ellipse_mask(w, h, cx, 9.8, 5.6, 2.3)
    for (x, y) in flange_pts:
        is_border = any((x + ox, y + oy) not in flange_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            put_px(img, x, y, steel[0])
        else:
            put_px(img, x, y, steel[4] if x < 15 else (steel[3] if x < 18 else steel[2]))
    put_px(img, 12, 10, steel[5])
    put_px(img, 19, 10, steel[4])

    # Forged vertical iron lifting eye/loop (x=11..20, y=2..10, inner hole x=14..17, y=5..7)
    loop_pts = set()
    for y in range(2, 11):
        for x in range(11, 21):
            if y == 2 and (x < 13 or x > 18):
                continue
            if y == 3 and (x < 12 or x > 19):
                continue
            # Inner eye cutout
            if 14 <= x <= 17 and 5 <= y <= 7:
                continue
            loop_pts.add((x, y))

    # Clear transparent sky inside the upper eye cutout (y=5..7)
    for y in range(5, 8):
        for x in range(14, 18):
            if y <= 7:
                img.putpixel((x, y), (0, 0, 0, 0))

    for (x, y) in loop_pts:
        is_border = any((x + ox, y + oy) not in loop_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            # Blend cleanly into flange base at y=10
            if y == 10 and 12 <= x <= 19:
                put_px(img, x, y, steel[1] if x > 15 else steel[2])
            else:
                put_px(img, x, y, steel[0])
        else:
            if y == 3 and x <= 16:
                c = steel[6]
            elif x <= 13 and y <= 7:
                c = steel[5]
            elif x <= 16:
                c = steel[4]
            elif x <= 18:
                c = steel[3]
            else:
                c = steel[2]
            put_px(img, x, y, c)

    # 5. Round green porthole in front (center cx=15.5, cy=27.5, diameter 12px)
    py_c = 27.5
    # Subtle drop shadow under bottom-right of porthole frame
    for (x, y) in fill_ellipse_mask(w, h, 16.2, 28.4, 5.8, 5.8):
        if (x, y) in hull_pts and y >= 31:
            put_px(img, x, y, copper[1])

    outer_bezel = fill_ellipse_mask(w, h, cx, py_c, 5.8, 5.8)
    inner_glass = fill_ellipse_mask(w, h, cx, py_c, 3.7, 3.7)

    # Brass porthole bezel
    for (x, y) in outer_bezel - inner_glass:
        is_outer = any((x + ox, y + oy) not in outer_bezel for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        is_inner = any((x + ox, y + oy) in inner_glass for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        angle_val = (x - cx) + (y - py_c)
        if is_outer:
            c = brass[0]
        elif is_inner:
            c = brass[1] if angle_val < 0 else brass[2]
        else:
            if angle_val < -3.0:
                c = brass[5]
            elif angle_val < -0.5:
                c = brass[4]
            elif angle_val < 2.5:
                c = brass[3]
            else:
                c = brass[1]
        put_px(img, x, y, c)

    # 4 bezel bolts around the brass ring
    for bx, by in ((12, 24), (19, 24), (12, 31), (19, 31)):
        put_px(img, bx, by, brass[5] if bx + by < 43 else brass[3])

    # Round sea-green glass lens
    for (x, y) in inner_glass:
        dx = x - cx
        dy = y - py_c
        is_rim = any((x + ox, y + oy) not in inner_glass for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_rim and (dx + dy < 0.5):
            # Deep recessed glass shadow under top-left bezel lip
            c = green[0] if (dx + dy < -1.5) else green[1]
        elif dx + dy > 2.2:
            # Translucent emerald caustic bounce on lower-right
            c = green[4]
        elif dx + dy > 0.2:
            c = green[3]
        else:
            c = green[2]
        put_px(img, x, y, c)

    # Crisp specular highlight glint on green porthole glass
    put_px(img, 14, 25, green[5])
    put_px(img, 15, 25, green[5])
    put_px(img, 14, 26, green[5])
    put_px(img, 17, 29, green[4])

    return img


def draw_giant_pulley_block() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    soil = PAL["soil"]
    straw = PAL["straw"]
    wood = PAL["wood"]
    brass = PAL["yellow"]
    steel = PAL["steel"]
    rope = PAL["asphalt"]

    # 1. Compact beach sand drift & contact shadow under the tipped pulley block
    sand_pts = (
        fill_ellipse_mask(w, h, 16.5, 24.5, 13.0, 5.2)
        | fill_ellipse_mask(w, h, 22.0, 22.8, 7.2, 4.5)
        | fill_ellipse_mask(w, h, 9.5, 23.8, 6.8, 4.0)
    )
    for (x, y) in sand_pts:
        is_border = any((x + ox, y + oy) not in sand_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            put_px(img, x, y, straw[0])
        else:
            # Top-left lit beach sand ripples
            val = (x - 10) * 0.25 + (y - 20) * 0.8
            if y <= 21 and x < 14:
                c = straw[5]
            elif val < 3.5:
                c = straw[5] if (x + y) % 4 != 0 else straw[4]
            elif val < 6.5:
                c = straw[4]
            elif val < 8.8:
                c = straw[3]
            else:
                c = straw[2]
            put_px(img, x, y, c)

    # Opaque contact shadow cast into the sand right beneath the tipped block
    for (x, y) in fill_ellipse_mask(w, h, 16.5, 24.2, 11.2, 3.6):
        if (x, y) in sand_pts:
            put_px(img, x, y, straw[1])
    for (x, y) in fill_ellipse_mask(w, h, 16.8, 24.0, 9.8, 2.7):
        if (x, y) in sand_pts:
            put_px(img, x, y, soil[0])

    # 2. Oversized oval oak pulley block lying tipped at ~14 degrees
    # Upper cheek oval centered at (16.2, 13.6), semi-axes a=10.8, b=5.7, tilted +14 deg
    theta = math.radians(14.0)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)
    cx, cy = 16.2, 13.6
    a_ax, b_ax = 10.8, 5.7

    def in_tilted_oval(px: float, py: float, shrink_a: float = 0.0, shrink_b: float = 0.0) -> tuple[bool, float, float]:
        dx = px - cx
        dy = py - cy
        u = dx * cos_t + dy * sin_t
        v = -dx * sin_t + dy * cos_t
        aa = max(0.5, a_ax - shrink_a)
        bb = max(0.5, b_ax - shrink_b)
        inside = (u / aa) ** 2 + (v / bb) ** 2 <= 1.0
        return inside, u, v

    top_cheek = set()
    for y in range(w):
        for x in range(w):
            inside, _, _ = in_tilted_oval(x, y)
            if inside:
                top_cheek.add((x, y))

    # Extrude 7 pixels downward in Y for thick 3D front/side shell (double cheek + waist score)
    depth_h = 7
    side_map: dict[tuple[int, int], int] = {}
    for d in range(depth_h, 0, -1):
        for (tx, ty) in top_cheek:
            p = (tx, ty + d)
            if p not in top_cheek:
                # Keep smallest d (closest to top cheek) for layered depth
                side_map[p] = d

    all_block = top_cheek | set(side_map.keys())

    # Draw 3D front/side wall of the oak block (double cheeks + recessed waist rope groove)
    for (x, y), d in side_map.items():
        is_outer = any((x + ox, y + oy) not in all_block for ox, oy in ((-1, 0), (1, 0), (0, 1)))
        _, u, _ = in_tilted_oval(x, y - d)

        if is_outer or d == depth_h:
            put_px(img, x, y, wood[0])
            continue

        if d in (3, 4):
            # Recessed central score/channel between upper and lower oak cheeks
            if u < -1.5:
                # Tarred rope strop seated snugly inside the waist groove on the left/crown end
                c = rope[3] if (x + y) % 2 == 0 else rope[2]
                if d == 4:
                    c = rope[1]
            elif u > 7.8:
                # Open swallow gap at right tail end showing a glint of the brass wheel edge
                c = brass[2] if d == 3 else brass[1]
            else:
                c = wood[1] if u < 3.0 else wood[0]
        elif d in (1, 2):
            # Upper oak cheek front thickness
            if u < -3.0:
                c = wood[4] if d == 1 else wood[3]
            elif u < 4.0:
                c = wood[3] if d == 1 else wood[2]
            else:
                c = wood[2] if d == 1 else wood[1]
        else:
            # Lower oak cheek front thickness (d == 5, 6)
            if u < -2.0:
                c = wood[3] if d == 5 else wood[2]
            elif u < 4.0:
                c = wood[2] if d == 5 else wood[1]
            else:
                c = wood[1]
        put_px(img, x, y, c)

    # Draw broad upper oak cheek (visible top plane, ~42% of block height)
    for (x, y) in top_cheek:
        is_back_edge = any((x + ox, y + oy) not in all_block for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        is_front_lip = (x, y + 1) in side_map
        _, u, v = in_tilted_oval(x, y)

        if is_back_edge:
            put_px(img, x, y, wood[0])
            continue

        if is_front_lip:
            # Rounded front bevel separating top plane from darker vertical cheek side
            c = wood[5] if u < 1.5 else (wood[4] if u < 6.5 else wood[3])
        else:
            # Domed oak cheek shading (top-left light) + longitudinal oak grain
            light = -u * 0.25 - v * 0.75
            grain = int(round(v * 2.2)) % 4 == 0
            if light > 3.2:
                c = wood[6]
            elif light > 0.8:
                c = wood[6] if (grain and u < 0) else wood[5]
            elif light > -1.8:
                c = wood[3] if grain else wood[4]
            else:
                c = wood[3]
        put_px(img, x, y, c)

    # Small banked sand drift overlapping 1-2px of the sunken lower-right edge
    for sx, sy, sc in (
        (21, 26, straw[3]), (22, 26, straw[4]), (23, 25, straw[4]), (24, 25, straw[4]),
        (25, 24, straw[4]), (26, 23, straw[3]), (22, 25, straw[1]), (25, 23, straw[2]),
    ):
        put_px(img, sx, sy, sc)

    # 3. Oblong slot in the oak cheek with gleaming grooved brass wheel visible inside
    # Centered slightly right of cheek midpoint (u in [-3.8, +5.8], v in [-2.2, +2.0])
    for (x, y) in top_cheek:
        _, u, v = in_tilted_oval(x, y)
        su = u - 1.1  # slot-local longitudinal coord (-4.8 .. +4.8)
        sv = v + 0.1  # slot-local transverse coord (-2.2 .. +2.2)

        if abs(su) <= 4.9 and abs(sv) <= 2.2:
            # Outer mortise bevel cut into the oak cheek
            if abs(su) > 4.0 or abs(sv) > 1.55:
                if sv < 0 or su < -3.8:
                    put_px(img, x, y, wood[0])
                else:
                    put_px(img, x, y, wood[2] if su > 3.8 else wood[5])
            else:
                # Interior of the slot: dark end clearance + curved grooved brass wheel
                if abs(su) > 3.35:
                    put_px(img, x, y, wood[0])
                elif abs(su) > 2.75:
                    put_px(img, x, y, brass[0] if su > 0 else brass[2])
                else:
                    # Grooved brass wheel (sheave): bright top/bottom flanges + concave center groove
                    if sv < -0.45:
                        c = brass[5] if su < 0.2 else (brass[4] if su < 1.8 else brass[3])
                    elif sv <= 0.45:
                        # Central rope groove on the brass wheel
                        c = brass[2] if su < 0.5 else brass[1]
                    else:
                        c = brass[4] if su < 0.6 else (brass[3] if su < 2.0 else brass[2])
                    put_px(img, x, y, c)

    # Iron axle pin & brass bushing piercing the oak cheek perpendicular to the wheel slot
    put_px(img, 15, 17, brass[3])
    put_px(img, 15, 18, brass[1])
    put_px(img, 16, 17, steel[5])
    put_px(img, 17, 17, steel[3])
    put_px(img, 16, 18, steel[2])
    put_px(img, 17, 18, steel[0])

    # 4. Tarred rope loop folded back over the top of the upper-left oak block
    # Cast shadow on the upper-left oak cheek directly underneath the folded rope loop
    for sx in range(7, 16):
        for sy in (9, 10):
            if (sx, sy) in top_cheek:
                put_px(img, sx, sy, wood[1] if sy == 9 else wood[2])

    # Build thick 3px tarred rope path along smooth piecewise segments
    # Path wraps up from front-left waist groove (5,15) -> arches up (6,4) -> folds over top (15,6) -> returns (8,8)
    segments = [
        ((5.2, 15.0), (4.2, 11.5)),
        ((4.2, 11.5), (4.3, 7.2)),
        ((4.3, 7.2), (6.5, 4.0)),
        ((6.5, 4.0), (10.5, 3.0)),
        ((10.5, 3.0), (14.2, 3.8)),
        ((14.2, 3.8), (15.6, 5.8)),
        ((15.6, 5.8), (13.8, 8.0)),
        ((13.8, 8.0), (9.5, 8.2)),
        ((9.5, 8.2), (6.5, 7.8)),
    ]

    rope_pts = set()
    for (x0, y0), (x1, y1) in segments:
        steps = int(math.hypot(x1 - x0, y1 - y0) * 6) + 1
        for i in range(steps + 1):
            t = i / steps
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            for yy in range(int(py) - 2, int(py) + 3):
                for xx in range(int(px) - 2, int(px) + 3):
                    if 0 <= xx < w and 0 <= yy < h:
                        if (xx - px) ** 2 + (yy - py) ** 2 <= 1.32 ** 2:
                            rope_pts.add((xx, yy))

    # Guarantee crisp open eye inside the folded rope loop (x=8..12, y=5..6)
    for hx, hy in ((8, 5), (9, 5), (10, 5), (11, 5), (12, 5), (8, 6), (9, 6), (10, 6), (11, 6), (12, 6)):
        rope_pts.discard((hx, hy))

    for (x, y) in rope_pts:
        is_border = any((x + ox, y + oy) not in rope_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            put_px(img, x, y, rope[0])
        else:
            # Diagonal twisted hemp strand texture with top-left pitch sheen
            twist = (x + y) % 3
            if y <= 4 and x <= 13:
                c = rope[5] if twist == 0 else rope[4]
            elif x <= 6 and y <= 11:
                c = rope[4] if twist != 2 else rope[2]
            else:
                c = rope[4] if twist == 0 else (rope[3] if twist == 1 else rope[2])
            put_px(img, x, y, c)

    # Tarred seizing whipping collar pinching the rope throat at (x=6..7, y=7..9)
    put_px(img, 6, 8, rope[4])
    put_px(img, 7, 8, rope[3])
    put_px(img, 6, 9, rope[2])
    put_px(img, 7, 9, rope[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sailmakers-bench", (48, 32), draw_sailmakers_bench()),
        ("fa-diving-bell", (32, 48), draw_diving_bell()),
        ("fa-giant-pulley-block", (32, 32), draw_giant_pulley_block()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()