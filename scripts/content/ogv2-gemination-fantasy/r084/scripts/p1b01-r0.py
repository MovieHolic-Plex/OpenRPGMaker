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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_ellipse_mask(cx: float, cy: float, rx: float, ry: float, w: int, h: int) -> set[tuple[int, int]]:
    pts = set()
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def is_boundary(pt: tuple[int, int], mask: set[tuple[int, int]]) -> bool:
    x, y = pt
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def validate_sprite(img: Image.Image, exp_w: int, exp_h: int, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (exp_w, exp_h):
        raise ValueError(f"{sprite_id}: size must be {(exp_w, exp_h)}, got {img.size}")
    for y in range(exp_h):
        for x in range(exp_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-dune-watermelon-drums (48x32)
# ---------------------------------------------------------------------------
def draw_single_watermelon_drum(
    img: Image.Image,
    cx: float,
    cy_top: float,
    rx_top: float,
    ry_top: float,
    h_bowl: float,
    cy_ring: float,
    rx_ring: float,
    ry_ring: float,
    ring_thick: float,
    rx_rind_in: float,
    ry_rind_in: float,
    rx_hide: float,
    ry_hide: float,
    n_stripes: float,
    seeds: list[tuple[int, int]],
) -> None:
    w, h = img.size
    straw = PAL["straw"]
    foliage = PAL["foliage"]
    green = PAL["green"]
    moss = PAL["moss"]
    red = PAL["red"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # Helper to draw woven ring (either full or front half)
    ring_pts = set()
    for y in range(max(0, int(cy_ring - ry_ring - 2)), min(h, int(cy_ring + ry_ring + ring_thick + 3))):
        for x in range(max(0, int(cx - rx_ring - 2)), min(w, int(cx + rx_ring + 3))):
            # Tube swept along ellipse (cx + rx_ring*cos t, cy_ring + ry_ring*sin t)
            # Check vertical offset across ellipse slices
            dx_norm = (x - cx) / rx_ring
            if abs(dx_norm) <= 1.05:
                clamped = max(-1.0, min(1.0, dx_norm))
                # Front arc y center and back arc y center
                sin_t = math.sqrt(max(0.0, 1.0 - clamped * clamped))
                y_front = cy_ring + ry_ring * sin_t
                y_back = cy_ring - ry_ring * sin_t
                if abs(y - y_front) <= ring_thick * 0.55 or abs(y - y_back) <= ring_thick * 0.45:
                    ring_pts.add((x, y))

    def paint_ring_pixel(x: int, y: int) -> None:
        if is_boundary((x, y), ring_pts):
            put(img, x, y, straw[0])
            return
        dx_n = (x - cx) / rx_ring
        dy_local = y - (cy_ring + ry_ring * math.sqrt(max(0.0, 1.0 - min(1.0, dx_n * dx_n))))
        # Diagonal woven braid wave + top-left lighting
        weave = math.sin(x * 1.45 + y * 1.35)
        light = -dx_n * 0.55 - (dy_local / max(1.0, ring_thick)) * 0.45
        score = light + weave * 0.38
        if score > 0.42:
            col = straw[5]
        elif score > 0.12:
            col = straw[4]
        elif score > -0.18:
            col = straw[3]
        elif score > -0.45:
            col = straw[2]
        else:
            col = straw[1]
        put(img, x, y, col)

    # 1. Back half of woven ring
    for x, y in ring_pts:
        if y <= cy_ring + 0.5:
            paint_ring_pixel(x, y)

    # 2. Watermelon hemisphere bowl
    bowl_pts = set()
    for y in range(int(math.floor(cy_top)), min(h, int(math.ceil(cy_top + h_bowl + 1)))):
        dy = (y - cy_top) / h_bowl
        if dy > 1.0:
            continue
        half_w = rx_top * math.sqrt(max(0.0, 1.0 - dy * dy))
        for x in range(int(math.floor(cx - half_w - 0.5)), int(math.ceil(cx + half_w + 0.5)) + 1):
            dx = (x - cx) / rx_top
            if dx * dx + dy * dy <= 1.0:
                bowl_pts.add((x, y))

    top_outer = fill_ellipse_mask(cx, cy_top, rx_top, ry_top, w, h)
    full_melon = bowl_pts | top_outer

    for x, y in bowl_pts:
        if (x, y) in top_outer:
            continue
        if is_boundary((x, y), full_melon):
            put(img, x, y, foliage[0])
            continue
        dy = max(0.0, (y - cy_top) / h_bowl)
        half_w = max(1.0, rx_top * math.sqrt(max(0.02, 1.0 - dy * dy)))
        lon = math.asin(max(-1.0, min(1.0, (x - cx) / half_w)))
        wobble = 0.10 * math.sin(y * 1.6 + cx * 0.5)
        is_light_stripe = math.cos((lon + wobble) * n_stripes) > 0.05

        nx = (x - cx) / rx_top
        ny = dy
        # Top-left light vector (-0.65, -0.5, 0.57)
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny * 0.7)))
        lum = -0.62 * nx - 0.38 * ny + 0.55 * nz

        if is_light_stripe:
            if lum > 0.58:
                col = foliage[6]
            elif lum > 0.32:
                col = foliage[5]
            elif lum > 0.05:
                col = foliage[4]
            elif lum > -0.22:
                col = foliage[3]
            else:
                col = foliage[2]
        else:
            if lum > 0.45:
                col = green[2]
            elif lum > 0.12:
                col = foliage[2]
            elif lum > -0.18:
                col = foliage[1]
            else:
                col = foliage[0]
        put(img, x, y, col)

    # 3. Front half of woven ring cradling bottom of watermelon
    front_ring = {(x, y) for (x, y) in ring_pts if y > cy_ring + 0.2}
    for x, y in front_ring:
        # Contact crease right along inner top of front ring against melon
        if (x, y - 1) in bowl_pts and (x, y - 1) not in front_ring:
            put(img, x, y, straw[0])
        else:
            paint_ring_pixel(x, y)

    # 4. Top cut face: outer green skin + pale inner rind + thick red rim + taut tan hide
    rind_inner = fill_ellipse_mask(cx, cy_top, rx_rind_in, ry_rind_in, w, h)
    red_outer = fill_ellipse_mask(cx, cy_top, rx_rind_in - 0.6, ry_rind_in - 0.4, w, h)
    hide_mask = fill_ellipse_mask(cx, cy_top - 0.15, rx_hide, ry_hide, w, h)

    for x, y in top_outer:
        nx = (x - cx) / rx_top
        ny = (y - cy_top) / ry_top
        top_light = -0.55 * nx - 0.45 * ny

        if is_boundary((x, y), top_outer):
            # Top-left outer cut edge slightly lighter dark green, bottom-right darkest
            if (x, y + 1) in bowl_pts and y > cy_top:
                put(img, x, y, foliage[1] if nx < -0.2 else foliage[0])
            else:
                put(img, x, y, foliage[0])
        elif (x, y) not in rind_inner:
            # Thin pale green-white rind transition
            put(img, x, y, moss[5] if top_light > 0.1 else (moss[4] if top_light > -0.25 else moss[2]))
        elif (x, y) not in red_outer:
            put(img, x, y, moss[4] if top_light > 0.0 else moss[3])
        elif (x, y) not in hide_mask:
            # Thick red watermelon flesh rim
            if is_boundary((x, y), red_outer) and top_light < -0.35:
                col = red[1]
            elif top_light > 0.32:
                col = red[5]
            elif top_light > 0.06:
                col = red[4]
            elif top_light > -0.22:
                col = red[3]
            elif top_light > -0.45:
                col = red[2]
            else:
                col = red[1]
            put(img, x, y, col)
        else:
            # Taut tan hide cap
            hx = (x - cx) / rx_hide
            hy = (y - (cy_top - 0.15)) / ry_hide
            h_light = -0.55 * hx - 0.50 * hy
            if is_boundary((x, y), hide_mask):
                put(img, x, y, cedar[1] if h_light < 0.2 else cedar[2])
            else:
                if h_light > 0.35:
                    col = cream[5]
                elif h_light > 0.08:
                    col = cedar[6]
                elif h_light > -0.20:
                    col = cedar[5]
                else:
                    col = cedar[4]
                put(img, x, y, col)

    # Small rawhide tension stitches around the hide perimeter gripping into the red rim
    stitch_angles = [0.3, 1.05, 1.85, 2.6, 3.5, 4.4, 5.3, 6.0]
    for ang in stitch_angles:
        sx = int(round(cx + (rx_hide + 0.35) * math.cos(ang)))
        sy = int(round((cy_top - 0.15) + (ry_hide + 0.35) * math.sin(ang)))
        if (sx, sy) in red_outer:
            put(img, sx, sy, cream[4] if math.cos(ang) < 0.3 else cedar[4])

    # Tiny dark watermelon seeds embedded in the thick red rim
    for sx, sy in seeds:
        if (sx, sy) in red_outer and (sx, sy) not in hide_mask:
            put(img, sx, sy, ink[0])


def make_dune_watermelon_drums() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]

    # Contact shadows under both woven rings (opaque dark shades)
    sh_big = fill_ellipse_mask(15.5, 27.6, 11.2, 2.6, 48, 32)
    sh_sml = fill_ellipse_mask(36.5, 28.5, 8.6, 2.1, 48, 32)
    all_sh = sh_big | sh_sml
    for x, y in all_sh:
        put(img, x, y, ink[1] if is_boundary((x, y), all_sh) and x > 14 else ink[0])

    # Large watermelon drum (left)
    draw_single_watermelon_drum(
        img=img,
        cx=15.0,
        cy_top=9.2,
        rx_top=12.4,
        ry_top=5.3,
        h_bowl=15.6,
        cy_ring=24.6,
        rx_ring=10.2,
        ry_ring=2.8,
        ring_thick=3.0,
        rx_rind_in=11.3,
        ry_rind_in=4.6,
        rx_hide=7.6,
        ry_hide=2.3,
        n_stripes=5.5,
        seeds=[(6, 9), (11, 13), (19, 13), (24, 9), (14, 5)],
    )

    # Smaller watermelon drum (right, slightly forward)
    draw_single_watermelon_drum(
        img=img,
        cx=36.2,
        cy_top=13.8,
        rx_top=9.3,
        ry_top=4.1,
        h_bowl=12.0,
        cy_ring=25.8,
        rx_ring=7.6,
        ry_ring=2.2,
        ring_thick=2.6,
        rx_rind_in=8.3,
        ry_rind_in=3.5,
        rx_hide=5.2,
        ry_hide=1.6,
        n_stripes=4.5,
        seeds=[(29, 14), (35, 17), (43, 14), (37, 11)],
    )

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-sandstone-kangaroo-rat-statue (32x32)
# ---------------------------------------------------------------------------
def make_sandstone_kangaroo_rat_statue() -> Image.Image:
    random.seed(107)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    soil = PAL["soil"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]

    # 1. Contact shadow beneath square plinth
    for y in range(28, 31):
        for x in range(3, 30):
            if (x == 3 and y == 30) or (x == 29 and y == 30) or (x == 29 and y == 27):
                continue
            put(img, x, y, ink[1] if (x >= 28 or y == 30) else ink[0])

    # 2. Square sandstone plinth in 3/4 top-down view (horizontal edges, foreshortened top)
    # Top plane: y = 20..24, widening gently from x=6..25 at y=20 to x=4..27 at y=24
    for y in range(20, 25):
        t = (y - 20) / 4.0
        xl = int(round(6 - 2 * t))
        xr = int(round(25 + 2 * t))
        for x in range(xl, xr + 1):
            if y == 20 or x == xl or x == xr:
                put(img, x, y, soil[0])
            elif y == 24:
                # Front bevel ridge of plinth top plane
                if x < 15:
                    put(img, x, y, cream[5])
                elif x < 23:
                    put(img, x, y, cream[4])
                else:
                    put(img, x, y, cream[3])
            else:
                # Shaded under statue center, lit on outer top-left corners
                dist_c = abs(x - 15.5)
                if dist_c < 7.5 and y >= 21:
                    put(img, x, y, soil[3])
                elif x < 14:
                    put(img, x, y, cream[4])
                elif x < 21:
                    put(img, x, y, cream[3])
                else:
                    put(img, x, y, cream[2])

    # Plinth vertical front face: y = 25..27 (x = 4..27), stepped base molding y = 28..29 (x = 3..28)
    for y in range(25, 28):
        for x in range(4, 28):
            if x == 4 or x == 27:
                put(img, x, y, soil[0])
            elif y == 25:
                put(img, x, y, soil[3] if (10 <= x <= 21) else (cream[2] if x < 16 else cream[1]))
            else:
                # Recessed carved panel on front face (x=8..23, y=26..27)
                if 8 <= x <= 23 and y == 26:
                    col = cream[1] if x < 17 else soil[3]
                elif x < 12:
                    col = cream[3]
                elif x < 20:
                    col = cream[2]
                else:
                    col = cream[1]
                put(img, x, y, col)

    # Weathering cracks on plinth front
    put(img, 9, 26, soil[2])
    put(img, 10, 27, soil[2])
    put(img, 21, 26, soil[2])

    # Stepped base molding y = 28..29
    for x in range(3, 29):
        if x == 3 or x == 28:
            put(img, 3, 28, soil[0])
            put(img, 28, 28, soil[0])
        else:
            put(img, x, 28, cream[3] if x < 14 else (cream[2] if x < 22 else soil[3]))
        put(img, x, 29, soil[0])

    # 3. Curved tufted sandstone tail wrapping right side of statue onto plinth
    tail_pts = set()
    tail_centers = [
        (22.5, 21.5, 1.7),
        (24.5, 21.8, 1.6),
        (26.2, 21.2, 1.5),
        (27.2, 19.6, 1.5),
        (27.3, 17.8, 1.5),
        (26.6, 16.0, 2.1),  # tufted tip
    ]
    for tx, ty, tr in tail_centers:
        tail_pts |= fill_ellipse_mask(tx, ty, tr, tr, 32, 32)
    for x, y in tail_pts:
        if is_boundary((x, y), tail_pts):
            put(img, x, y, cedar[0])
        else:
            if y <= 16 and x <= 27:
                put(img, x, y, cedar[5])
            elif x <= 26 and y <= 20:
                put(img, x, y, cedar[4])
            elif y >= 22:
                put(img, x, y, cedar[2])
            else:
                put(img, x, y, cedar[3])

    # 4. Squat kangaroo-rat statue body, ears, and head
    ear_l = fill_ellipse_mask(9.2, 5.6, 3.8, 3.7, 32, 32)
    ear_r = fill_ellipse_mask(21.8, 5.6, 3.8, 3.7, 32, 32)
    ear_l_in = fill_ellipse_mask(9.5, 6.0, 2.0, 1.9, 32, 32)
    ear_r_in = fill_ellipse_mask(21.5, 6.0, 2.0, 1.9, 32, 32)

    for ear_mask, inner_mask, is_left in [(ear_l, ear_l_in, True), (ear_r, ear_r_in, False)]:
        for x, y in ear_mask:
            if is_boundary((x, y), ear_mask):
                put(img, x, y, cedar[0])
            elif (x, y) in inner_mask:
                put(img, x, y, cedar[2] if is_left else cedar[1])
            else:
                cx_e = 9.2 if is_left else 21.8
                light = -(x - cx_e) * 0.2 - (y - 5.6) * 0.25 + (0.2 if is_left else -0.1)
                if light > 0.35:
                    put(img, x, y, cedar[6])
                elif light > 0.0:
                    put(img, x, y, cedar[5])
                elif light > -0.3:
                    put(img, x, y, cedar[4])
                else:
                    put(img, x, y, cedar[2])

    # Squat body + haunches + head combined volume
    body_pts = set()
    body_pts |= fill_ellipse_mask(15.5, 17.5, 8.3, 5.8, 32, 32)  # wide squat haunches
    body_pts |= fill_ellipse_mask(15.5, 13.8, 6.8, 4.5, 32, 32)  # chest / shoulders
    head_pts = fill_ellipse_mask(15.5, 7.6, 6.0, 4.4, 32, 32) | fill_ellipse_mask(15.5, 9.8, 3.8, 2.5, 32, 32)
    statue_core = body_pts | head_pts

    for x, y in body_pts:
        if (x, y) in head_pts and y < 11:
            continue
        if is_boundary((x, y), statue_core):
            put(img, x, y, cedar[0])
            continue
        nx = (x - 15.5) / 8.3
        ny = (y - 16.0) / 6.8
        lum = -0.58 * nx - 0.38 * ny + 0.35
        if lum > 0.62:
            col = cedar[6]
        elif lum > 0.32:
            col = cedar[5]
        elif lum > 0.02:
            col = cedar[4]
        elif lum > -0.25:
            col = cedar[3]
        else:
            col = cedar[2]
        put(img, x, y, col)

    for x, y in head_pts:
        if is_boundary((x, y), head_pts):
            # Soft chin crease against chest, dark outline outside
            if (x, y) in body_pts and y >= 10:
                put(img, x, y, cedar[1] if x >= 14 else cedar[2])
            else:
                put(img, x, y, cedar[0])
            continue
        nx = (x - 15.5) / 6.0
        ny = (y - 7.5) / 4.5
        lum = -0.52 * nx - 0.48 * ny + 0.42
        if lum > 0.78:
            col = cream[5]
        elif lum > 0.48:
            col = cedar[6]
        elif lum > 0.18:
            col = cedar[5]
        elif lum > -0.15:
            col = cedar[4]
        else:
            col = cedar[3]
        put(img, x, y, col)

    # Carved sandstone facial details (eyes + snout nose)
    for ex in (12, 19):
        put(img, ex, 7, cedar[0])
        put(img, ex, 8, cedar[1])
        put(img, ex, 9, cedar[6] if ex == 12 else cedar[5])
    put(img, 15, 9, cream[5])
    put(img, 15, 10, cedar[1])
    put(img, 16, 10, cedar[1])

    # 5. Elongated kangaroo-rat hind feet resting on plinth top plane
    foot_l = {(x, y) for x in range(6, 12) for y in range(22, 25) if not (x == 6 and y == 22)}
    foot_r = {(x, y) for x in range(20, 26) for y in range(22, 25) if not (x == 25 and y == 22)}
    for foot, is_left in [(foot_l, True), (foot_r, False)]:
        for x, y in foot:
            if is_boundary((x, y), foot):
                put(img, x, y, cedar[0])
            else:
                put(img, x, y, cedar[5] if is_left else cedar[4])
        # Carved toe notches at front edge y=23
        if is_left:
            put(img, 7, 23, cedar[2])
            put(img, 9, 23, cedar[2])
        else:
            put(img, 22, 23, cedar[2])
            put(img, 24, 23, cedar[2])

    # 6. Giant carved seed (nearly as large as belly: x=11..20, y=12..22)
    seed_pts = set()
    for y in range(12, 23):
        t = (y - 12) / 10.0  # 0 at top tip, 1 at rounded base
        # Plump sunflower/desert seed profile
        half_w = 4.7 * math.sin(math.pi * (0.12 + 0.78 * t))
        for x in range(int(math.floor(15.5 - half_w)), int(math.ceil(15.5 + half_w)) + 1):
            if abs(x - 15.5) <= half_w + 0.15:
                seed_pts.add((x, y))

    # 1px shadow beneath seed onto belly/plinth
    for x, y in seed_pts:
        if (x, y + 1) not in seed_pts and y + 1 <= 23:
            put(img, x, y + 1, cedar[0])

    for x, y in seed_pts:
        if is_boundary((x, y), seed_pts):
            put(img, x, y, straw[0])
            continue
        nx = (x - 15.5) / 4.8
        ny = (y - 17.0) / 5.2
        lum = -0.55 * nx - 0.45 * ny + 0.35
        # Carved central vertical seed ridge + subtle hull stripe
        if x == 15 and 14 <= y <= 20:
            col = straw[5] if y <= 17 else straw[4]
        elif x == 16 and 14 <= y <= 20:
            col = straw[2]
        elif lum > 0.55:
            col = straw[5]
        elif lum > 0.22:
            col = straw[4]
        elif lum > -0.12:
            col = straw[3]
        else:
            col = straw[2]
        put(img, x, y, col)

    # 7. Round forepaws clasping left and right sides of the giant seed
    paw_l = fill_ellipse_mask(10.6, 16.0, 2.7, 2.4, 32, 32)
    paw_r = fill_ellipse_mask(20.4, 16.0, 2.7, 2.4, 32, 32)

    for paw, cx_p, is_left in [(paw_l, 10.6, True), (paw_r, 20.4, False)]:
        # Cast shadow from paw onto seed
        for x, y in paw:
            sx = x + (1 if is_left else -1)
            if (sx, y + 1) in seed_pts and (sx, y + 1) not in paw:
                put(img, sx, y + 1, straw[1])
        for x, y in paw:
            if is_boundary((x, y), paw):
                put(img, x, y, cedar[0])
            else:
                nx = (x - cx_p) / 2.7
                ny = (y - 16.0) / 2.4
                lum = -0.5 * nx - 0.5 * ny + (0.35 if is_left else 0.15)
                if lum > 0.5:
                    put(img, x, y, cream[5] if is_left else cedar[6])
                elif lum > 0.15:
                    put(img, x, y, cedar[5])
                else:
                    put(img, x, y, cedar[4] if is_left else cedar[3])

    # Tiny carved finger notches on gripping paws
    put(img, 12, 16, cedar[2])
    put(img, 19, 16, cedar[2])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-caravan-fig-roll-chest (48x32)
# ---------------------------------------------------------------------------
def make_caravan_fig_roll_chest() -> Image.Image:
    random.seed(209)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    rooftile = PAL["rooftile"]
    brick = PAL["brick"]
    steel = PAL["steel"]

    # Right end lid-seam y coordinates for dx = 0..12 (x = 32..44)
    ys_end = [16, 16, 15, 15, 15, 14, 14, 14, 13, 13, 13, 12, 12]
    # Top arch y coordinates of exposed right end for dx = 0..12
    ytop_end = [13, 10, 8, 6, 5, 4, 4, 4, 4, 5, 6, 8, 10]

    # 1. Contact shadow beneath chest front and angled right end
    for x in range(2, 35):
        for y in range(28, 31):
            if (x == 2 and y == 30) or (x == 34 and y == 30):
                continue
            put(img, x, y, ink[1] if y == 30 else ink[0])
    for dx in range(13):
        x = 32 + dx
        yb = ys_end[dx] + 11
        for sy in range(yb + 1, yb + 4):
            put(img, x + 1, sy, ink[1] if sy == yb + 3 else ink[0])

    # 2. Lower wooden caravan chest front face (x = 3..32, y = 16..27 + feet y = 28)
    for y in range(16, 28):
        for x in range(3, 33):
            if x == 3 or x == 32 or y == 27:
                put(img, x, y, wood[0])
            elif y == 17:
                # Shadow directly under overhanging half-round lid lip
                put(img, x, y, wood[1])
            elif x in (4, 5, 30, 31):
                # Corner vertical timber posts
                put(img, x, y, wood[3] if x < 10 else wood[2])
            elif y in (20, 24):
                # Horizontal plank groove
                put(img, x, y, wood[2])
            elif y in (21, 25):
                # Plank top-edge catchlight
                put(img, x, y, wood[5] if x < 18 else wood[4])
            else:
                put(img, x, y, wood[4] if x < 20 else wood[3])

    # Sturdy caravan skid feet at front corners (y = 28)
    for fx0, fx1 in [(3, 7), (28, 32)]:
        for x in range(fx0, fx1 + 1):
            put(img, x, 28, wood[0] if (x in (fx0, fx1)) else wood[1])
            put(img, x, 29, wood[0])

    # Lower chest exposed right end face (x = 32..44, shaded darker per top-left lighting)
    for dx in range(13):
        x = 32 + dx
        y0 = ys_end[dx]
        y1 = y0 + 11
        for y in range(y0, y1 + 1):
            if dx == 0 or dx == 12 or y == y0 or y == y1:
                put(img, x, y, wood[0])
            elif dx in (1, 11) or y == y0 + 1:
                put(img, x, y, wood[1])
            elif (y - y0) in (4, 8):
                put(img, x, y, wood[1])
            else:
                put(img, x, y, wood[2])
        # Corner feet on right end
        if dx <= 2 or dx >= 10:
            put(img, x, y1 + 1, wood[0])

    # Iron caravan carry-handle ring on right end of lower chest
    for hx, hy, hc in [
        (37, 19, steel[2]), (38, 19, steel[3]), (39, 19, steel[2]),
        (37, 20, steel[3]), (39, 20, steel[1]),
        (37, 21, steel[2]), (38, 21, steel[1]), (39, 21, steel[1]),
    ]:
        put(img, hx, hy, hc)

    # 3. Half-round ochre lid main barrel (horizontal generators extending 29px left from right end)
    # Row-by-row left start x_left(y) matching the exact 3D half-cylinder curvature
    row_left = {
        4: 8,
        5: 7,
        6: 6,
        7: 6,
        8: 5,
        9: 5,
        10: 4,
        11: 4,
        12: 4,
        13: 3,
        14: 3,
        15: 3,
        16: 3,
    }
    row_right = {
        4: 40,
        5: 36,
        6: 35,
        7: 34,
        8: 34,
        9: 33,
        10: 33,
        11: 33,
        12: 32,
        13: 32,
        14: 32,
        15: 32,
        16: 32,
    }

    for y in range(4, 17):
        xl = row_left[y]
        xr = row_right[y]
        for x in range(xl, xr + 1):
            if y == 4 or y == 16 or x == xl:
                put(img, x, y, yellow[0])
                continue
            # Cylindrical top-left lighting across curved half-round ochre lid
            horiz_fade = (x - xl) / 34.0
            if y == 5:
                col = yellow[4] if horiz_fade < 0.65 else yellow[3]
            elif y in (6, 7):
                col = yellow[5] if horiz_fade < 0.45 else yellow[4]
            elif y in (8, 9):
                col = yellow[4] if horiz_fade < 0.55 else yellow[3]
            elif y in (10, 11):
                col = yellow[3] if horiz_fade < 0.70 else yellow[2]
            elif y in (12, 13):
                col = yellow[2] if horiz_fade < 0.75 else orange[2]
            elif y == 14:
                col = orange[3] if horiz_fade < 0.35 else yellow[2]
            else:  # y == 15 overhanging front rim
                col = yellow[2] if horiz_fade < 0.4 else yellow[1]

            # Subtle ochre surface texture speckles
            if (x * 7 + y * 13) % 19 == 0 and 6 <= y <= 13:
                col = orange[3] if y >= 10 else yellow[4]
            put(img, x, y, col)

    # 4. Exposed right end of half-round ochre lid + dark fig-colored spiral
    end_pts = set()
    for dx in range(13):
        x = 32 + dx
        for y in range(ytop_end[dx], ys_end[dx] + 1):
            end_pts.add((x, y))

    for dx in range(13):
        x = 32 + dx
        yt = ytop_end[dx]
        yb = ys_end[dx]
        for y in range(yt, yb + 1):
            if dx == 0 or dx == 12 or y == yt or y == yb or is_boundary((x, y), end_pts):
                put(img, x, y, yellow[0])
            else:
                # Shaded right-facing ochre cross-section, warm golden contrast for dark spiral
                if dx <= 5 and y <= yt + 3:
                    put(img, x, y, yellow[4])
                elif dx <= 8 and y <= yb - 2:
                    put(img, x, y, yellow[3])
                else:
                    put(img, x, y, yellow[2])

    # Exact single-track spiral path in (dx, y) with guaranteed 1px ochre separation between turns
    spiral_dx_y = [
        (6, 10), (7, 10), (7, 9), (6, 8), (5, 8),
        (4, 9), (4, 10), (4, 11), (5, 12), (6, 12), (7, 12),
        (8, 11), (9, 10), (9, 9), (9, 8), (8, 7),
        (7, 6), (6, 6), (5, 6), (4, 6),
        (3, 7), (2, 8), (2, 9), (2, 10), (2, 11), (2, 12), (2, 13),
    ]
    for idx, (dx, sy) in enumerate(spiral_dx_y):
        sx = 32 + dx
        if idx <= 3:
            # Deep dark fig core
            fcol = rooftile[0]
        elif sy <= 7:
            # Upper curve of dark fig filling
            fcol = rooftile[1]
        elif idx % 3 == 0:
            # Rich burgundy-fig jam variation
            fcol = brick[1]
        else:
            fcol = rooftile[1] if dx <= 6 else brick[0]
        put(img, sx, sy, fcol)

    # 5. Central iron caravan lock escutcheon on front face (x = 15..19, y = 16..22)
    for y in range(16, 23):
        for x in range(15, 20):
            if (x in (15, 19) and y == 22):
                continue
            if x == 15 or x == 19 or y == 22 or (y == 21 and x in (15, 19)):
                put(img, x, y, steel[0])
            elif x == 17 and y in (18, 19, 20):
                # Keyhole
                put(img, x, y, steel[0])
            else:
                put(img, x, y, steel[5] if (x == 16 and y <= 19) else (steel[4] if y <= 19 else steel[3]))

    # 6. Two broad leather straps (5px wide each) arching across the half-round lid and buckling in front
    strap_curve_dx = {
        3: 6,   # 1px proud crest over y=4 top ridge
        4: 6,
        5: 5,
        6: 4,
        7: 3,
        8: 2,
        9: 2,
        10: 1,
        11: 1,
        12: 1,
        13: 0,
        14: 0,
        15: 0,
        16: 0,
    }

    for base_x in (8, 22):
        # Across curved half-round lid (y = 3..16)
        for y in range(3, 17):
            sx0 = base_x + strap_curve_dx[y]
            if y == 3:
                # Proud top silhouette cap of strap
                for dx_s in range(1, 4):
                    put(img, sx0 + dx_s, y, darkwood[0])
                continue
            for dx_s in range(5):
                x = sx0 + dx_s
                if dx_s in (0, 4):
                    put(img, x, y, darkwood[0])
                else:
                    if y <= 5:
                        col = cha[5] if dx_s == 1 else cha[4]
                    elif y <= 8:
                        col = cha[5] if dx_s == 2 else cha[4]
                    elif y <= 11:
                        col = darkwood[5] if dx_s <= 2 else darkwood[4]
                    elif y <= 14:
                        col = darkwood[4] if dx_s <= 2 else darkwood[3]
                    else:
                        col = darkwood[2]
                    # Subtle saddle-stitch dot along inner strap edges
                    if dx_s in (1, 3) and y in (6, 9, 12):
                        col = cha[6] if y <= 9 else cha[4]
                    put(img, x, y, col)
            # 1px cast shadow immediately to the right of the strap on the ochre lid
            if 5 <= y <= 15:
                put(img, sx0 + 5, y, yellow[1] if y >= 10 else yellow[2])

        # Front vertical strap drop + metal buckle on lower chest face (y = 17..23)
        for y in range(17, 24):
            for dx_s in range(5):
                x = base_x + dx_s
                if y == 23 and dx_s in (0, 4):
                    continue
                if dx_s in (0, 4) or y == 23 or (y == 22 and dx_s in (0, 4)):
                    put(img, x, y, darkwood[0])
                else:
                    put(img, x, y, darkwood[4] if dx_s == 1 else darkwood[3])

        # Bright metal buckle frame at y = 18..20
        for bx in range(base_x, base_x + 5):
            put(img, bx, 18, steel[0] if bx in (base_x, base_x + 4) else steel[5])
            put(img, bx, 20, steel[0] if bx in (base_x, base_x + 4) else steel[3])
        put(img, base_x, 19, steel[0])
        put(img, base_x + 1, 19, steel[5])
        put(img, base_x + 2, 19, steel[1])  # buckle tongue center
        put(img, base_x + 3, 19, steel[4])
        put(img, base_x + 4, 19, steel[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dune-watermelon-drums", 48, 32, make_dune_watermelon_drums),
        ("fa-sandstone-kangaroo-rat-statue", 32, 32, make_sandstone_kangaroo_rat_statue),
        ("fa-caravan-fig-roll-chest", 48, 32, make_caravan_fig_roll_chest),
    ]

    for sprite_id, exp_w, exp_h, builder in sprites:
        img = builder()
        validate_sprite(img, exp_w, exp_h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()