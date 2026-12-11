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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, col)


def is_boundary(mask: set[tuple[int, int]], x: int, y: int, w: int, h: int) -> bool:
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def ellipse_mask(cx: float, cy: float, rx: float, ry: float, w: int, h: int) -> set[tuple[int, int]]:
    pts: set[tuple[int, int]] = set()
    for y in range(h):
        for x in range(w):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 1.0:
                pts.add((x, y))
    return pts


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-lodge-boot-wash-trough (48x32)
# ---------------------------------------------------------------------------
def build_boot_wash_trough() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    glass = PAL["glass"]
    teal = PAL["teal"]
    soil = PAL["soil"]
    straw = PAL["straw"]
    darkwood = PAL["darkwood"]
    cha = PAL["cha"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the oval stave tub
    sh_outer = ellipse_mask(25.0, 23.3, 18.4, 6.8, w, h)
    sh_inner = ellipse_mask(24.7, 23.0, 17.2, 6.1, w, h)
    for x, y in sh_outer:
        if y >= 18:
            put(img, x, y, pavement[0])
    for x, y in sh_inner:
        if y >= 18:
            put(img, x, y, ink[0])

    # 2. Coopered wooden stave tub frustum (top rim to tapered base)
    # Top outer ellipse: (24.5, 12.0), rx=19.8, ry=5.8
    # Bottom base ellipse: (24.5, 22.0), rx=16.8, ry=6.3
    tub_mask: set[tuple[int, int]] = set()
    pixel_t: dict[tuple[int, int], float] = {}
    pixel_u: dict[tuple[int, int], float] = {}
    steps = 48
    for i in range(steps + 1):
        t = i / steps
        cy = 12.0 + 10.0 * t
        rx = 19.8 - 3.0 * t
        ry = 5.8 + 0.5 * t
        for y in range(h):
            for x in range(w):
                val = ((x - 24.5) / rx) ** 2 + ((y - cy) / ry) ** 2
                if val <= 1.0:
                    tub_mask.add((x, y))
                    # Front-wall parameter favors highest t on front face
                    if (x, y) not in pixel_t or t > pixel_t[(x, y)]:
                        pixel_t[(x, y)] = t
                        pixel_u[(x, y)] = (x - 24.5) / rx

    stave_seams = [-0.76, -0.52, -0.26, 0.0, 0.26, 0.52, 0.76]

    for x, y in tub_mask:
        u = pixel_u[(x, y)]
        if is_boundary(tub_mask, x, y, w, h):
            put(img, x, y, wood[0] if (u > 0.35 or y >= 26) else cedar[0])
            continue

        # Base cylindrical shading from top-left light
        if u < -0.78:
            shade = 3
        elif u < -0.35:
            shade = 5
        elif u < 0.05:
            shade = 4
        elif u < 0.42:
            shade = 3
        elif u < 0.74:
            shade = 2
        else:
            shade = 1

        # Tapered stave seams and subtle plank bevels
        is_seam = False
        is_left_bevel = False
        for s in stave_seams:
            if abs(u - s) < 0.032:
                is_seam = True
                break
            if 0.032 <= (u - s) < 0.075:
                is_left_bevel = True

        if is_seam:
            col = wood[1] if u > 0.3 else cedar[1]
        else:
            adj = shade + (1 if (is_left_bevel and shade < 5 and u < 0.4) else 0)
            # Subtle woodgrain variation
            if (x * 7 + y * 3) % 13 == 0 and adj > 1:
                adj -= 1
            col = wood[1] if (u > 0.78 and adj <= 1) else cedar[adj]
        put(img, x, y, col)

    # Two riveted iron hoops wrapping the front/sides of the stave tub
    for t_hoop in (0.28, 0.74):
        cy_h = 12.0 + 10.0 * t_hoop
        rx_h = 19.8 - 3.0 * t_hoop
        ry_h = 5.8 + 0.5 * t_hoop
        for x in range(4, 45):
            dx_n = (x - 24.5) / (rx_h + 0.4)
            if abs(dx_n) <= 1.0:
                y_front = int(round(cy_h + ry_h * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))))
                for dy_h in (0, 1):
                    yy = y_front + dy_h
                    if (x, yy) in tub_mask or abs(dx_n) > 0.92:
                        if abs(dx_n) > 0.93 or (dy_h == 1 and (x, yy + 1) not in tub_mask):
                            hcol = steel[0]
                        elif dx_n < -0.35:
                            hcol = steel[4] if dy_h == 0 else steel[3]
                        elif dx_n < 0.25:
                            hcol = steel[3] if dy_h == 0 else steel[2]
                        else:
                            hcol = steel[2] if dy_h == 0 else steel[1]
                        # Small bright rivets along upper row of hoop
                        if dy_h == 0 and x in (10, 17, 25, 32, 39) and abs(dx_n) < 0.88:
                            hcol = steel[5] if dx_n < 0.3 else steel[4]
                        put(img, x, yy, hcol)

    # 3. Tub top rim & hollow interior
    top_outer = ellipse_mask(24.5, 12.0, 19.8, 5.8, w, h)
    top_inner = ellipse_mask(24.5, 12.3, 17.0, 4.3, w, h)
    water_ellipse = ellipse_mask(24.5, 14.5, 16.8, 4.2, w, h)

    for x, y in top_outer:
        u = (x - 24.5) / 19.8
        if is_boundary(top_outer, x, y, w, h):
            put(img, x, y, cedar[0] if u < 0.55 else wood[0])
        elif (x, y) not in top_inner:
            if is_boundary(top_outer - top_inner, x, y, w, h) and (x, y - 1) in top_inner:
                # Front inner rim bevel
                put(img, x, y, cedar[3] if u < 0.3 else cedar[2])
            elif any((x + dx, y + dy) in top_inner for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                put(img, x, y, cedar[1] if y < 12 else cedar[2])
            else:
                # Flat top wooden rim
                if u < -0.2 and y <= 14:
                    rcol = cedar[6]
                elif u < 0.35:
                    rcol = cedar[5]
                else:
                    rcol = cedar[4]
                # Radial stave joint ticks on rim
                if x in (9, 15, 22, 28, 35, 40):
                    rcol = cedar[3]
                put(img, x, y, rcol)

    # Interior back stave wall & murky muddy wash water
    for x, y in top_inner:
        u = (x - 24.5) / 17.0
        if (x, y) not in water_ellipse:
            # Inner stave wall (shadowed on left, lit from top-left on back-right)
            if u < -0.35:
                icol = cedar[1]
            elif u < 0.15:
                icol = cedar[2]
            elif u < 0.65:
                icol = cedar[3]
            else:
                icol = cedar[2]
            if x in (12, 17, 22, 27, 32, 37):
                icol = cedar[1] if u >= -0.35 else cedar[0]
            put(img, x, y, icol)
        else:
            # Wash water surface with muddy plumes near the boot and bright ripples on right
            if 15 <= x <= 30 and 12 <= y <= 16:
                wcol = soil[2] if (x + y) % 3 != 0 else teal[1]
            elif u < -0.25:
                wcol = glass[1]
            elif u < 0.35:
                wcol = teal[2] if y >= 13 else glass[2]
            else:
                wcol = glass[3]
            put(img, x, y, wcol)

    # Water sheen ripples & muddy swirl accents on right half of tub
    hline(img, 34, 38, 12, glass[5])
    put(img, 39, 13, glass[4])
    hline(img, 35, 37, 14, glass[4])
    put(img, 36, 12, glass[6])
    hline(img, 29, 32, 15, soil[3])
    put(img, 33, 15, teal[3])

    # Cast shadow from overhanging boot shaft onto left rim and outer staves
    for x in range(4, 13):
        for y in range(10, 16):
            if (x, y) in tub_mask and (x - 7.5) ** 2 / 18.0 + (y - 12.5) ** 2 / 7.0 <= 1.0:
                cur = img.getpixel((x, y))
                if cur in (cedar[5], cedar[6], cedar[4]):
                    put(img, x, y, cedar[2])
                elif cur == cedar[3]:
                    put(img, x, y, cedar[1])

    # 4. Muddy tall boot on its side (shaft over upper-left rim, broad ridged sole facing forward)
    # 4a. Boot shaft arching over upper-left rim: cuff (5, 8.2) -> over rim (11.5, 6.8) -> ankle (19.5, 11.2)
    shaft_mask: set[tuple[int, int]] = set()
    shaft_v: dict[tuple[int, int], float] = {}
    shaft_t: dict[tuple[int, int], float] = {}
    for i in range(65):
        t = i / 64.0
        # Quadratic Bezier spine arching smoothly over the rim
        bx = (1 - t) ** 2 * 4.8 + 2 * (1 - t) * t * 11.2 + t ** 2 * 19.8
        by = (1 - t) ** 2 * 8.2 + 2 * (1 - t) * t * 5.2 + t ** 2 * 11.4
        rad = 3.6 if t < 0.16 else (3.25 - 0.15 * math.sin(t * math.pi))
        for y in range(2, 18):
            for x in range(2, 25):
                dist = math.hypot(x - bx, y - by)
                if dist <= rad:
                    shaft_mask.add((x, y))
                    # Signed perpendicular offset for cylindrical top-to-bottom shading
                    vn = (y - by) / rad
                    if (x, y) not in shaft_t or abs(vn) < abs(shaft_v[(x, y)]):
                        shaft_v[(x, y)] = vn
                        shaft_t[(x, y)] = t

    # Leather pull loop at top of cuff
    shaft_mask.update({(3, 4), (4, 4), (3, 5)})
    for pt in ((3, 4), (4, 4), (3, 5)):
        shaft_v[pt] = -0.8
        shaft_t[pt] = 0.0

    for x, y in shaft_mask:
        vn = shaft_v.get((x, y), 0.0)
        t = shaft_t.get((x, y), 0.5)
        if is_boundary(shaft_mask, x, y, w, h):
            put(img, x, y, darkwood[0])
        else:
            # Cylindrical dark chestnut leather + mud streaks
            if vn < -0.38:
                bcol = cha[5] if t < 0.55 else cha[4]
            elif vn < 0.12:
                bcol = darkwood[5] if t < 0.65 else darkwood[4]
            elif vn < 0.55:
                bcol = darkwood[3]
            else:
                bcol = darkwood[2]
            # Cuff collar band highlight
            if 0.06 <= t <= 0.16 and vn < 0.35:
                bcol = cha[5] if vn < -0.15 else cha[4]
            # Dried & wet mud splatters on shaft
            if (x + y * 2) % 7 == 0 and (vn > -0.1 or t > 0.55):
                bcol = soil[4] if vn < 0.25 else soil[3]
            elif t > 0.72 and vn > 0.15:
                bcol = soil[2]
            put(img, x, y, bcol)

    # Dark hollow opening of the overhanging boot cuff on the far left
    for y in range(6, 11):
        for x in range(3, 6):
            if ((x - 4.3) / 1.4) ** 2 + ((y - 8.3) / 2.3) ** 2 <= 1.0:
                put(img, x, y, darkwood[0] if x == 4 else darkwood[1])

    # 4b. 3/4 Foot upper (vamp & rounded toe cap behind/above the forward-facing sole)
    vamp_mask: set[tuple[int, int]] = set()
    for y in range(5, 16):
        for x in range(17, 36):
            in_heel = ((x - 20.0) / 3.0) ** 2 + ((y - 11.2) / 3.1) ** 2 <= 1.0
            in_mid = ((x - 25.0) / 4.8) ** 2 + ((y - 9.8) / 2.8) ** 2 <= 1.0
            in_toe = ((x - 30.2) / 4.2) ** 2 + ((y - 9.8) / 3.3) ** 2 <= 1.0
            if in_heel or in_mid or in_toe:
                vamp_mask.add((x, y))

    for x, y in vamp_mask:
        if is_boundary(vamp_mask, x, y, w, h):
            # Smooth crease where ankle transitions from shaft to foot
            if x <= 19 and (x, y) in shaft_mask:
                put(img, x, y, darkwood[2])
            else:
                put(img, x, y, darkwood[0])
        else:
            if y <= 7 or (x >= 28 and y <= 8):
                vcol = cha[5]
            elif y <= 9:
                vcol = darkwood[5] if x >= 27 else darkwood[4]
            else:
                vcol = darkwood[3]
            # Mud caked along lower vamp & toe
            if (x in (21, 22, 29, 31, 32) and y >= 9) or (x == 30 and y == 9):
                vcol = soil[4] if y == 9 else soil[3]
            put(img, x, y, vcol)

    # Lacing cross-stitches along the instep ridge
    for lx in (23, 25, 27):
        put(img, lx, 8, straw[3])
        put(img, lx, 9, darkwood[1])

    # 4c. Broad ridged sole facing forward (heel block + arch waist + broad lugged forefoot)
    sole_mask: set[tuple[int, int]] = set()
    for x in range(18, 35):
        if 18 <= x <= 22:
            # Chunky heel block
            y_top, y_bot = 11, 16
            if x == 18:
                y_top, y_bot = 12, 15
        elif 23 <= x <= 24:
            # Recessed arch waist
            y_top, y_bot = 11, 15
        else:
            # Broad forefoot pad with rounded toe on right
            if x in (25, 33):
                y_top, y_bot = 11, 16
            elif x == 34:
                y_top, y_bot = 12, 15
            else:
                y_top, y_bot = 10, 16
        for y in range(y_top, y_bot + 1):
            sole_mask.add((x, y))

    for x, y in sole_mask:
        on_edge = is_boundary(sole_mask, x, y, w, h)
        if on_edge:
            # Top welt seam against leather upper vs notched lug edge
            if (x, y - 1) in vamp_mask and (x, y - 1) not in sole_mask:
                put(img, x, y, straw[2] if x % 2 == 0 else soil[2])
            else:
                # Toothed lug profile along bottom/outer sole edge
                if y == 16 and x in (20, 22, 26, 28, 30, 32):
                    put(img, x, y, asphalt[2])
                else:
                    put(img, x, y, asphalt[0])
        else:
            # Bold ridged tread lugs & deep lug channels across sole face
            is_ridge_col = x in (20, 22, 26, 28, 30, 32)
            if 23 <= x <= 24:
                # Shadowed arch recess
                scol = asphalt[1] if y < 14 else asphalt[0]
            elif y == 13 and x >= 26:
                # Central longitudinal tread channel
                scol = asphalt[1]
            elif is_ridge_col:
                scol = asphalt[4] if y <= 12 else asphalt[3]
            else:
                scol = asphalt[1]

            # Mud clods stuck inside the sole treads
            if (x, y) in ((19, 14), (20, 15), (27, 14), (28, 14), (31, 12), (32, 13)):
                scol = soil[4] if y <= 13 else soil[3]
            elif (x, y) in ((21, 12), (29, 15)):
                scol = soil[5]
            put(img, x, y, scol)

    # 5. Re-anchor front tub rim lip (y >= 17) cleanly in front of water/sole bottom
    for x in range(8, 41):
        for y in range(17, 19):
            if (x, y) in top_outer and (x, y) not in top_inner:
                u = (x - 24.5) / 19.8
                if is_boundary(top_outer, x, y, w, h):
                    put(img, x, y, cedar[0] if u < 0.55 else wood[0])
                elif (x, y - 1) in top_inner or (x, y - 1) in sole_mask:
                    put(img, x, y, cedar[2] if u > 0.25 else cedar[3])
                else:
                    rcol = cedar[5] if u < 0.2 else cedar[4]
                    if x in (15, 22, 28, 35):
                        rcol = cedar[3]
                    put(img, x, y, rcol)

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-pinecone-bench-back (32x32)
# ---------------------------------------------------------------------------
def build_pinecone_bench_back() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    cedar = PAL["cedar"]
    aka = PAL["aka"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque ground contact shadow under the splayed legs and squat seat
    hline(img, 4, 27, 29, pavement[0])
    hline(img, 5, 9, 30, pavement[0])
    hline(img, 22, 26, 30, pavement[0])
    rect(img, 5, 29, 8, 30, ink[0])
    rect(img, 23, 29, 26, 30, ink[0])

    # 2. Single broad pine backboard cut into a 4-tier scalloped pinecone outline
    row_spans = {
        2: (14, 17),
        3: (12, 19),
        4: (11, 20),
        5: (12, 19),   # scallop indent 1
        6: (8, 23),
        7: (7, 24),
        8: (8, 23),    # scallop indent 2
        9: (6, 25),
        10: (5, 26),
        11: (5, 26),
        12: (7, 24),   # scallop indent 3
        13: (5, 26),
        14: (6, 25),
        15: (7, 24),
        16: (8, 23),
    }
    back_mask: set[tuple[int, int]] = set()
    for y, (x1, x2) in row_spans.items():
        for x in range(x1, x2 + 1):
            back_mask.add((x, y))

    for x, y in back_mask:
        if is_boundary(back_mask, x, y, w, h):
            put(img, x, y, cedar[0])
        elif (x, y - 1) not in back_mask or is_boundary(back_mask, x, y - 1, w, h):
            # 3/4 top-facing thickness bevel along crown and scalloped shoulders
            if x <= 15:
                put(img, x, y, cedar[6])
            elif x <= 20:
                put(img, x, y, cedar[5])
            else:
                put(img, x, y, cedar[4])
        else:
            # Base directional lighting across broad pine slab
            if x <= 12:
                put(img, x, y, cedar[4])
            elif x <= 19:
                put(img, x, y, cedar[3])
            else:
                put(img, x, y, cedar[2])

    # Carved overlapping pinecone scale reliefs across the backboard face
    scale_centers = [
        (13.5, 4.5), (17.5, 4.5),
        (10.5, 7.2), (15.5, 7.2), (20.5, 7.2),
        (8.5, 10.2), (13.2, 10.2), (17.8, 10.2), (22.5, 10.2),
        (10.5, 13.3), (15.5, 13.3), (20.5, 13.3),
    ]
    for scx, scy in scale_centers:
        ix = int(round(scx))
        iy = int(round(scy))
        # Lit upper-left scale crown & carved V-shadow under each scale lobe
        for dx, dy, mode in (
            (-1, 0, "hi"), (0, 0, "hi"), (1, 0, "mid"),
            (-2, 1, "sh"), (-1, 1, "sh"), (0, 1, "sh"), (1, 1, "sh"),
        ):
            px, py = ix + dx, iy + dy
            if (px, py) in back_mask and not is_boundary(back_mask, px, py, w, h):
                if mode == "hi":
                    put(img, px, py, cedar[5] if px <= 16 else cedar[4])
                elif mode == "mid":
                    put(img, px, py, cedar[4] if px <= 16 else cedar[3])
                else:
                    put(img, px, py, cedar[1])

    # 3. Broad russet seat (deep 3/4 top plane y=15..21 + chunky front apron y=22..24)
    seat_spans = {
        15: (7, 24),
        16: (6, 25),
        17: (5, 26),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (4, 27),
        24: (5, 26),
    }
    seat_mask: set[tuple[int, int]] = set()
    for y, (x1, x2) in seat_spans.items():
        for x in range(x1, x2 + 1):
            # Keep backboard sitting cleanly onto the rear center of the seat at y=15
            if y == 15 and 8 <= x <= 23:
                continue
            seat_mask.add((x, y))

    for x, y in seat_mask:
        # Outer border of russet seat
        if y == 24 or x == seat_spans[y][0] or x == seat_spans[y][1]:
            put(img, x, y, aka[0])
            continue
        if y == 15 or (y == 16 and (x <= 7 or x >= 24)):
            put(img, x, y, aka[0])
            continue

        if y == 16 and 8 <= x <= 23:
            # Junction crease & shadow where pine backboard meets russet seat top
            put(img, x, y, aka[1] if x >= 15 else aka[2])
        elif 17 <= y <= 20:
            # 3/4 horizontal top plane of the russet seat with saddled scoop sheen
            if y == 17 and 11 <= x <= 24:
                scol = aka[3] if x <= 17 else aka[2]
            elif x <= 14:
                scol = aka[5] if (8 <= x <= 13 and 18 <= y <= 19) else aka[4]
            elif x <= 21:
                scol = aka[4] if y >= 19 else aka[3]
            else:
                scol = aka[3] if y == 18 else aka[2]
            # Subtle woodgrain highlight on left seat scoop
            if y == 19 and 7 <= x <= 11:
                scol = aka[6]
            put(img, x, y, scol)
        elif y == 21:
            # Crisp front bevel ridge between top plane and vertical front apron
            if x <= 15:
                put(img, x, y, aka[6])
            elif x <= 22:
                put(img, x, y, aka[5])
            else:
                put(img, x, y, aka[3])
        else:
            # Vertical front thickness of the squat russet seat (y=22..23)
            if x <= 13:
                fcol = aka[3] if y == 22 else aka[2]
            elif x <= 21:
                fcol = aka[2]
            else:
                fcol = aka[1]
            put(img, x, y, fcol)

    # 4. Two chunky splayed pine front legs (y=25..29, tucking under seat at y=24)
    left_leg_rows = {
        24: (7, 11),
        25: (6, 10),
        26: (6, 10),
        27: (5, 9),
        28: (5, 9),
        29: (5, 8),
    }
    for y, (x1, x2) in left_leg_rows.items():
        if y == 24:
            hline(img, x1, x2, y, aka[0])
            continue
        if y == 29:
            hline(img, x1, x2, y, cedar[0])
            continue
        put(img, x1, y, cedar[0])
        put(img, x2, y, cedar[0])
        for x in range(x1 + 1, x2):
            if y == 25:
                put(img, x, y, cedar[2] if x < x2 - 1 else cedar[1])
            elif x == x1 + 1:
                put(img, x, y, cedar[5])
            elif x == x1 + 2:
                put(img, x, y, cedar[4] if y <= 27 else cedar[3])
            else:
                put(img, x, y, cedar[2])

    right_leg_rows = {
        24: (20, 24),
        25: (21, 25),
        26: (21, 25),
        27: (22, 26),
        28: (22, 26),
        29: (23, 26),
    }
    for y, (x1, x2) in right_leg_rows.items():
        if y == 24:
            hline(img, x1, x2, y, aka[0])
            continue
        if y == 29:
            hline(img, x1, x2, y, cedar[0])
            continue
        put(img, x1, y, cedar[0])
        put(img, x2, y, cedar[0])
        for x in range(x1 + 1, x2):
            if y == 25:
                put(img, x, y, cedar[1])
            elif x == x1 + 1:
                put(img, x, y, cedar[4] if y <= 27 else cedar[3])
            elif x == x1 + 2:
                put(img, x, y, cedar[2])
            else:
                put(img, x, y, cedar[1])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-trail-biscuit-wheelbarrow (48x32)
# ---------------------------------------------------------------------------
def build_trail_biscuit_wheelbarrow() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    floorwood = PAL["floorwood"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    brick = PAL["brick"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadows under rear legs and projecting front wooden wheel
    hline(img, 15, 19, 26, pavement[0])
    hline(img, 11, 18, 28, pavement[0])
    hline(img, 11, 18, 29, pavement[0])
    rect(img, 12, 28, 17, 29, ink[0])

    hline(img, 36, 46, 28, pavement[0])
    hline(img, 37, 45, 29, pavement[0])
    hline(img, 39, 43, 30, pavement[0])
    rect(img, 38, 28, 44, 29, ink[0])

    # 2. Far-side receding barrow parts (3/4 perspective depth cues)
    # Far rear handle (y=10..12, x=3..11)
    hline(img, 4, 11, 10, wood[0])
    put(img, 3, 11, wood[0])
    hline(img, 4, 6, 11, wood[5])
    hline(img, 7, 11, 11, wood[3])
    hline(img, 4, 11, 12, wood[0])

    # Far rear support leg peeking behind near leg (x=16..19, y=22..25)
    rect(img, 16, 22, 19, 25, wood[0])
    rect(img, 17, 22, 18, 24, wood[2])

    # Far wheel axle fork beam projecting forward behind the wheel (x=34..40, y=12..14)
    hline(img, 34, 40, 12, wood[0])
    hline(img, 34, 40, 13, wood[3])
    put(img, 41, 13, wood[0])
    hline(img, 34, 40, 14, wood[1])

    # 3. Shallow barrow tray — back wall, angled left end-wall, right nose-board, & straw bed
    # Back sideboard rim at y=8..10 (x=11..33)
    hline(img, 11, 33, 8, wood[0])
    hline(img, 11, 33, 9, wood[5])
    hline(img, 11, 33, 10, wood[2])

    # Tray open interior & straw/cloth bedding (trapezoid from y=10..16)
    for y in range(10, 17):
        t = (y - 9) / 7.0
        xl = int(round(11.5 - 2.5 * t))
        xr = int(round(33.0 + 2.0 * t))
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                put(img, x, y, wood[0])
            elif x == xl + 1:
                # 3/4 left rear end-board top thickness bevel
                put(img, x, y, wood[6] if y <= 14 else wood[5])
            elif y <= 12:
                put(img, x, y, wood[1])
            else:
                put(img, x, y, straw[4] if (x + y) % 2 == 0 else straw[3])

    # Exterior left angled rear wall (x=9..11, y=11..20)
    for y in range(11, 21):
        xl = 9 if y >= 15 else (10 if y >= 12 else 11)
        put(img, xl, y, wood[0])
        if xl + 1 <= 11:
            put(img, xl + 1, y, wood[4] if y <= 17 else wood[3])

    # Exterior right-facing angled nose-board (x=34..36, y=10..20, shaded darker away from light)
    for y in range(10, 21):
        xr = 34 if y <= 12 else (35 if y <= 15 else 36)
        put(img, xr, y, wood[0])
        put(img, xr - 1, y, wood[2] if y <= 15 else wood[1])

    # 4. Three upright round trail loaves (split brown crusts rising above the sideboards)
    def draw_trail_loaf(cx: float, cy: float, rx: float, ry: float, split_style: int) -> None:
        lmask: set[tuple[int, int]] = set()
        for y in range(2, 16):
            for x in range(9, 36):
                # Slightly squared upright loaf base & plump round domed crown
                dy = (y - cy) / ry
                rx_eff = rx * (1.04 if y >= cy else 1.0)
                dx = (x - cx) / rx_eff
                if dx * dx + dy * dy <= 1.0:
                    lmask.add((x, y))

        # Carve a subtle 1px split notch at the top crown for crispy silhouette read
        icx = int(round(cx))
        top_y = min(y for (_, y) in lmask)
        if (icx, top_y) in lmask and split_style == 1:
            lmask.discard((icx, top_y))

        for x, y in lmask:
            if is_boundary(lmask, x, y, w, h):
                put(img, x, y, floorwood[0])
                continue
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Rich golden-amber toasted brown crust shading from top-left light
            if dx < -0.25 and dy < 0.15:
                ccol = floorwood[5]
            elif dx < 0.25 and dy < 0.25:
                ccol = floorwood[4]
            elif dx < 0.55 and dy < 0.55:
                ccol = floorwood[3]
            elif dy < 0.72:
                ccol = floorwood[2]
            else:
                ccol = floorwood[1]
            put(img, x, y, ccol)

        # Split brown crust score openings revealing golden biscuit crumb inside
        if split_style == 0:
            # Diagonal slash split on left loaf
            crumb_pts = [(icx - 2, 8), (icx - 1, 7), (icx, 7), (icx, 6), (icx + 1, 6), (icx + 2, 5)]
            hi_pts = [(icx - 1, 7), (icx, 6)]
            lip_pts = [(icx - 1, 8), (icx + 1, 7), (icx + 2, 6), (icx - 2, 7)]
        elif split_style == 1:
            # Rustic cross / V-ear split on tall center loaf
            crumb_pts = [
                (icx, 4), (icx, 5), (icx, 6), (icx, 7), (icx, 8),
                (icx - 2, 6), (icx - 1, 6), (icx + 1, 6), (icx + 2, 6),
                (icx - 1, 5), (icx + 1, 7),
            ]
            hi_pts = [(icx, 5), (icx, 6), (icx - 1, 6)]
            lip_pts = [(icx - 2, 7), (icx - 1, 7), (icx + 1, 8), (icx + 2, 7), (icx + 1, 5)]
        else:
            # Reverse curved slash split on right loaf
            crumb_pts = [(icx - 2, 5), (icx - 1, 6), (icx, 6), (icx, 7), (icx + 1, 7), (icx + 2, 8)]
            hi_pts = [(icx - 1, 6), (icx, 6)]
            lip_pts = [(icx - 2, 6), (icx - 1, 7), (icx + 1, 8), (icx + 1, 6)]

        for px, py in lip_pts:
            if (px, py) in lmask and not is_boundary(lmask, px, py, w, h):
                put(img, px, py, brick[2] if px <= icx else floorwood[1])
        for px, py in crumb_pts:
            if (px, py) in lmask and not is_boundary(lmask, px, py, w, h):
                put(img, px, py, cream[5] if (px, py) in hi_pts else cream[4])

    # Draw left and right upright loaves first, then center loaf overlapping 1px cleanly
    draw_trail_loaf(14.8, 9.8, 4.3, 5.8, 0)
    draw_trail_loaf(30.2, 9.8, 4.3, 5.8, 2)
    draw_trail_loaf(22.5, 9.2, 4.6, 6.2, 1)

    # Straw liner wisps peeking just inside the front sideboard between loaves at y=15
    for sx in (11, 18, 19, 26, 27, 34):
        put(img, sx, 15, straw[5] if sx < 25 else straw[4])

    # 5. Projecting wooden wheel in front (x=35..46, y=13..27) with 3/4 top-left tread thickness
    # 3D back/top wooden tire cylinder thickness
    hline(img, 38, 42, 13, wood[0])
    put(img, 37, 14, wood[0])
    hline(img, 38, 41, 14, cedar[5])
    put(img, 42, 14, wood[4])
    hline(img, 43, 44, 14, wood[0])
    for yy in range(15, 24):
        tx = 35 if 17 <= yy <= 22 else 36
        put(img, tx, yy, wood[0])
        put(img, tx + 1, yy, cedar[5] if yy <= 19 else wood[4])

    # Front spoked wooden wheel face centered at (41, 21), rx=5, ry=6
    wheel_rows = {
        15: (39, 43),
        16: (37, 45),
        17: (36, 46),
        18: (36, 46),
        19: (36, 46),
        20: (36, 46),
        21: (36, 46),
        22: (36, 46),
        23: (36, 46),
        24: (36, 46),
        25: (36, 46),
        26: (37, 45),
        27: (39, 43),
    }
    # Clear wheel interior first so spoke gaps are crisp binary transparent holes
    for wy, (wx1, wx2) in wheel_rows.items():
        for wx in range(wx1, wx2 + 1):
            put(img, wx, wy, TRANSPARENT)

    for wy, (wx1, wx2) in wheel_rows.items():
        for wx in range(wx1, wx2 + 1):
            dx = wx - 41
            dy = wy - 21
            rn = math.sqrt((dx / 5.1) ** 2 + (dy / 6.1) ** 2)
            # Outer outline of front wheel face
            if wy in (15, 27) or wx in (wx1, wx2) or (wy in (16, 26) and wx in (wx1 + 1, wx2 - 1)):
                put(img, wx, wy, wood[0])
            elif rn >= 0.66:
                # Carved wooden felloe rim ring
                if dx + dy < -1:
                    put(img, wx, wy, cedar[5])
                elif dx + dy <= 2:
                    put(img, wx, wy, cedar[4] if wy <= 21 else wood[4])
                else:
                    put(img, wx, wy, wood[2] if wy <= 24 else wood[1])
            elif rn >= 0.50:
                # Inner outline of felloe ring, pierced by wooden spokes
                if dx == 0 or dy == 0 or abs(dx) == abs(dy):
                    put(img, wx, wy, cedar[4] if (dx + dy <= 0) else wood[3])
                else:
                    put(img, wx, wy, wood[0])

    # Wooden spokes + inner spoke outlines + iron-pinned hub at (41, 21)
    spoke_pts = [
        (41, 17), (41, 18), (41, 19),
        (41, 23), (41, 24), (41, 25),
        (38, 21), (39, 21), (43, 21), (44, 21),
        (39, 19), (43, 19), (39, 23), (43, 23),
    ]
    for sx, sy in spoke_pts:
        for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = sx + ndx, sy + ndy
            if img.getpixel((nx, ny)) == TRANSPARENT:
                put(img, nx, ny, wood[0])
    for sx, sy in spoke_pts:
        put(img, sx, sy, cedar[4] if (sx + sy <= 62) else wood[3])

    # Central wooden hub collar (40..42, 20..22) and steel axle pin
    rect(img, 40, 20, 42, 22, wood[0])
    put(img, 40, 20, cedar[4])
    put(img, 41, 20, cedar[4])
    put(img, 40, 21, wood[4])
    put(img, 42, 21, wood[2])
    put(img, 41, 22, wood[2])
    put(img, 41, 21, steel[5])

    # 6. Shallow front sideboard, continuous near handle -> chassis -> wheel fork, & near V-leg
    # Top 3/4 rim bevel of front sideboard at y=16 (x=9..35)
    put(img, 9, 16, wood[0])
    hline(img, 10, 25, 16, wood[6])
    hline(img, 26, 34, 16, wood[5])
    put(img, 35, 16, wood[0])

    # Shallow front sideboard plank face (y=17..20, x=9..35)
    for y in range(17, 21):
        put(img, 9, y, wood[0])
        put(img, 35, y, wood[0])
        for x in range(10, 35):
            if y == 19:
                # Subtle horizontal plank groove
                pcol = wood[2] if x <= 26 else wood[1]
            elif x <= 21:
                pcol = wood[4]
            elif x <= 29:
                pcol = wood[3]
            else:
                pcol = wood[2]
            put(img, x, y, pcol)

    # Steel corner reinforcement brackets on front sideboard
    for bx, shade_hi, shade_lo in ((10, steel[4], steel[2]), (34, steel[3], steel[1])):
        put(img, bx, 16, steel[5])
        put(img, bx, 17, shade_hi)
        put(img, bx, 18, steel[5])
        put(img, bx, 19, shade_lo)
        put(img, bx, 20, steel[0])

    # Near rear handle (x=2..9, y=18..20) sloping smoothly into chassis beam (x=9..40, y=20..22)
    hline(img, 3, 8, 18, wood[0])
    put(img, 2, 19, wood[0])
    hline(img, 3, 5, 19, wood[6])
    hline(img, 6, 9, 19, wood[5])
    hline(img, 3, 8, 20, wood[0])

    # Under-tray chassis rail & projecting near wheel fork (x=9..40, y=20..22)
    put(img, 8, 20, wood[4])
    hline(img, 9, 34, 21, wood[3])
    hline(img, 8, 35, 22, wood[0])

    # Near wheel fork extending from nose (x=35..40) right to the steel wheel hub bolt (41, 21)
    hline(img, 35, 40, 20, wood[0])
    hline(img, 35, 39, 21, wood[4])
    put(img, 40, 21, steel[3])
    hline(img, 35, 40, 22, wood[0])

    # Foreground wooden V-leg under rear of tray (x=12..19, y=22..28)
    leg_pts = [
        (12, 23, 14), (12, 24, 14), (13, 25, 15), (13, 26, 15), (13, 27, 16),
    ]
    for lx1, ly, lx2 in leg_pts:
        put(img, lx1, ly, wood[0])
        put(img, lx1 + 1, ly, wood[5] if ly <= 25 else wood[4])
        if lx1 + 2 < lx2:
            put(img, lx1 + 2, ly, wood[3])
        put(img, lx2, ly, wood[0])

    # Diagonal rear wooden brace strut of V-leg
    brace_pts = [
        (17, 23, 19), (16, 24, 18), (16, 25, 18), (15, 26, 17),
    ]
    for bx1, by, bx2 in brace_pts:
        put(img, bx1, by, wood[0])
        put(img, bx1 + 1, by, wood[3])
        put(img, bx2, by, wood[0])

    # Flat bottom outline of V-leg skid foot
    hline(img, 13, 16, 28, wood[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-boot-wash-trough", (48, 32), build_boot_wash_trough()),
        ("fa-pinecone-bench-back", (32, 32), build_pinecone_bench_back()),
        ("fa-trail-biscuit-wheelbarrow", (48, 32), build_trail_biscuit_wheelbarrow()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(out_dir) / f"{sprite_id}.png"
        img.save(str(out_path), format="PNG")


if __name__ == "__main__":
    main()