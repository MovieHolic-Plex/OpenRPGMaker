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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE_RGBA: dict[str, list[tuple[int, int, int, int]]] = {}
ALLOWED_RGB: set[tuple[int, int, int]] = set()
for _ramp, _shades in PALETTE_HEX.items():
    _list = []
    for _h in _shades:
        _rgb = hex_to_rgb(_h)
        ALLOWED_RGB.add(_rgb)
        _list.append((_rgb[0], _rgb[1], _rgb[2], 255))
    PALETTE_RGBA[_ramp] = _list


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    shades = PALETTE_RGBA[ramp]
    idx = max(0, min(len(shades) - 1, idx))
    return shades[idx]


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def get_px(img: Image.Image, x: int, y: int) -> tuple[int, int, int, int]:
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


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


def draw_line_px(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    draw.line([(x0, y0), (x1, y1)], fill=color, width=1)


# ---------------------------------------------------------------------------
# Sprite 1: fa-garden-artichoke-birdfeeder (32x32)
# ---------------------------------------------------------------------------
def draw_artichoke_scale(
    img: Image.Image,
    tx: float,
    ty: int,
    lx: float,
    rx: float,
    by: int,
    is_back: bool = False,
    clip_bowl: tuple[float, float, float, float] | None = None,
) -> None:
    h = max(1, by - ty)
    mask: set[tuple[int, int]] = set()
    bounds_per_y: dict[int, tuple[float, float]] = {}

    for y in range(ty, by + 1):
        t = (y - ty) / h
        # Pointed artichoke bract silhouette: sharp tip flaring to curved shoulders
        spread = math.pow(t, 0.72) + 0.16 * math.sin(t * math.pi)
        spread = min(1.06, spread)
        cur_l = tx + (lx - tx) * spread
        cur_r = tx + (rx - tx) * spread
        bounds_per_y[y] = (cur_l, cur_r)
        xi0 = int(math.floor(cur_l + 0.25))
        xi1 = int(math.ceil(cur_r - 0.25))
        if y == ty:
            xi0 = int(round(tx))
            xi1 = int(round(tx))
        for x in range(xi0, xi1 + 1):
            if clip_bowl is not None:
                bcx, bcy, brx, bry = clip_bowl
                if ((x - bcx) / brx) ** 2 + ((y - bcy) / bry) ** 2 > 1.0:
                    continue
            if 0 <= x < img.width and 0 <= y < img.height:
                mask.add((x, y))

    if not mask:
        return

    for (x, y) in mask:
        # Check boundary for crisp green[0] material outline
        is_top_or_side_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
        )
        is_bottom_clip_edge = False
        if clip_bowl is not None and (x, y + 1) not in mask and y >= by - 3:
            is_bottom_clip_edge = True

        if is_top_or_side_edge or is_bottom_clip_edge:
            put_px(img, x, y, C("green", 0))
            continue

        cur_l, cur_r = bounds_per_y[y]
        half_w = max(0.8, (cur_r - cur_l) * 0.5)
        mid_x = (cur_l + cur_r) * 0.5
        u = (x - mid_x) / half_w  # -1..1 across scale
        t = (y - ty) / h  # 0..1 top to base
        gx = (x - 15.5) / 13.5  # -1..1 across whole feeder

        if is_back:
            # Concave inner faces of back scales: right side catches top-left light
            val = 2.2 + 0.85 * gx - 0.55 * t - 0.25 * u
            if t < 0.28:
                val += 0.8
        else:
            # Convex outer glazed scales: global top-left light + local central ridge
            ridge = max(0.0, 1.0 - abs(u + 0.18) * 1.45) * 0.55
            tip_flare = 0.65 * (1.0 - min(1.0, t / 0.42))
            val = 2.55 - 1.05 * gx - 0.55 * t - 0.48 * u + ridge + tip_flare

        shade = int(round(val))
        shade = max(1, min(4, shade))
        put_px(img, x, y, C("green", shade))

        # Crisp glazed ceramic specular highlight near upper-left spine on lit scales
        if not is_back and gx < 0.32 and 0.14 <= t <= 0.36 and -0.45 <= u <= 0.05:
            if shade >= 4:
                put_px(img, x, y, C("green", 5))


def draw_artichoke_birdfeeder() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    # 1. Soft opaque contact shadow on ground
    fill_ellipse(img, 15.5, 28.4, 9.6, 2.1, C("pavement", 0))
    fill_ellipse(img, 15.5, 28.2, 7.2, 1.4, C("ink", 0))

    # 2. Short glazed green clay pedestal foot (y=23..29)
    for y in range(23, 30):
        for x in range(7, 25):
            # Flared base ellipse + short waist neck
            in_base = ((x - 15.5) / 7.6) ** 2 + ((y - 26.8) / 2.2) ** 2 <= 1.0
            in_neck = 10 <= x <= 21 and 23 <= y <= 26
            if not (in_base or in_neck):
                continue
            # Check neighbor for outline
            edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                nb_base = ((nx - 15.5) / 7.6) ** 2 + ((ny - 26.8) / 2.2) ** 2 <= 1.0
                nb_neck = 10 <= nx <= 21 and 23 <= ny <= 26
                if not (nb_base or nb_neck):
                    edge = True
                    break
            if edge:
                put_px(img, x, y, C("green", 0))
            else:
                gx = (x - 15.5) / 7.0
                if y <= 24:
                    # Tucked under bowl overhang shadow
                    put_px(img, x, y, C("green", 1 if gx < -0.2 else 0))
                else:
                    val = 2.7 - 1.3 * gx - 0.35 * (y - 26.0)
                    sh = max(1, min(4, int(round(val))))
                    put_px(img, x, y, C("green", sh))
    # Specular glaze glint on top-left foot moulding
    put_px(img, 10, 26, C("green", 5))
    put_px(img, 11, 26, C("green", 5))

    # 3. Back crown of overlapping pointed artichoke scales
    draw_artichoke_scale(img, tx=15.5, ty=1, lx=11.5, rx=19.5, by=9, is_back=True)
    draw_artichoke_scale(img, tx=10.0, ty=2, lx=6.5, rx=14.5, by=10, is_back=True)
    draw_artichoke_scale(img, tx=21.0, ty=2, lx=16.5, rx=24.5, by=10, is_back=True)
    draw_artichoke_scale(img, tx=5.0, ty=4, lx=2.5, rx=10.0, by=12, is_back=True)
    draw_artichoke_scale(img, tx=26.0, ty=4, lx=21.0, rx=28.5, by=12, is_back=True)
    # Small glaze catchlights on upper-left rims of back scales
    for gx_pt, gy_pt in ((5, 5), (10, 3), (15, 2), (21, 3)):
        if get_px(img, gx_pt, gy_pt)[3] == 255:
            put_px(img, gx_pt, gy_pt, C("green", 4))

    # 4. Inner glazed clay rim & Ochre mound of birdseed (top plane ~38% height)
    fill_ellipse(img, 15.5, 10.6, 10.8, 5.2, C("green", 0))
    fill_ellipse(img, 15.5, 10.7, 10.0, 4.7, C("green", 1))

    seed_pixels: list[tuple[int, int]] = []
    for y in range(5, 16):
        for x in range(5, 27):
            # Mounded seed dome: wide ellipse + gentle central heap peaking at y=5..6
            dx = (x - 15.5) / 9.5
            heap_cy = 10.8 - 1.15 * max(0.0, 1.0 - dx * dx)
            dy = (y - heap_cy) / 4.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                seed_pixels.append((x, y))
                if d2 > 0.82:
                    put_px(img, x, y, C("yellow", 0))
                else:
                    # Top-left lit ochre seed mound
                    lit = 3.2 - 1.15 * dx - 0.95 * dy
                    idx = max(1, min(4, int(round(lit))))
                    put_px(img, x, y, C("yellow", idx))

    # Granular birdseed texture across the ochre mound
    seed_set = set(seed_pixels)
    for (x, y) in seed_pixels:
        if ((x - 15.5) / 9.5) ** 2 + ((y - 10.3) / 4.2) ** 2 > 0.76:
            continue
        r_val = rng.random()
        if (x + y * 3) % 5 == 0 and r_val < 0.75:
            if x < 17 and y < 11:
                put_px(img, x, y, C("yellow", 5 if r_val < 0.3 else 4))
            else:
                put_px(img, x, y, C("straw", 4))
        elif (x * 3 + y) % 6 == 0 and r_val < 0.7:
            put_px(img, x, y, C("orange", 3 if x < 18 else 2))
        elif (x + y) % 7 == 0 and (x, y + 1) in seed_set:
            put_px(img, x, y, C("yellow", 1))

    # 5. Solid bowl backing for front tiers (strictly y >= 12 so seeds stay visible)
    for y in range(12, 25):
        for x in range(4, 28):
            if ((x - 15.5) / 11.8) ** 2 + ((y - 17.2) / 7.5) ** 2 <= 1.0:
                put_px(img, x, y, C("green", 0))

    # 6. Overlapping front tiers of pointed artichoke scales (botanical back-to-front:
    # inner/upper scales first, middle broad scales overlapping their bases, lower
    # chalice scales cradling the bottom above the foot)
    bowl_clip = (15.5, 16.8, 13.8, 8.5)

    # Upper-front inner scales clasping the front of the ochre seed mound
    draw_artichoke_scale(img, tx=2.5, ty=8, lx=1.5, rx=8.5, by=17, clip_bowl=bowl_clip)
    draw_artichoke_scale(img, tx=28.5, ty=8, lx=22.5, rx=29.5, by=17, clip_bowl=bowl_clip)
    draw_artichoke_scale(img, tx=7.5, ty=10, lx=4.0, rx=12.0, by=18, clip_bowl=bowl_clip)
    draw_artichoke_scale(img, tx=23.5, ty=10, lx=19.0, rx=27.0, by=18, clip_bowl=bowl_clip)
    draw_artichoke_scale(img, tx=13.0, ty=11, lx=9.0, rx=17.0, by=19, clip_bowl=bowl_clip)
    draw_artichoke_scale(img, tx=18.5, ty=11, lx=14.5, rx=22.0, by=19, clip_bowl=bowl_clip)

    # Middle tier of broad pointed scales (widest silhouette x=2..29)
    draw_artichoke_scale(img, tx=2.0, ty=12, lx=1.5, rx=9.5, by=21, clip_bowl=bowl_clip)
    draw_artichoke_scale(img, tx=29.0, ty=12, lx=21.5, rx=29.5, by=21, clip_bowl=bowl_clip)
    draw_artichoke_scale(img, tx=9.0, ty=13, lx=4.5, rx=14.0, by=22, clip_bowl=bowl_clip)
    draw_artichoke_scale(img, tx=22.0, ty=13, lx=17.0, rx=26.5, by=22, clip_bowl=bowl_clip)
    draw_artichoke_scale(img, tx=15.5, ty=14, lx=10.5, rx=20.5, by=23, clip_bowl=bowl_clip)

    # Lower chalice scales wrapping down into the foot waist
    lower_clip = (15.5, 16.8, 12.2, 8.3)
    draw_artichoke_scale(img, tx=5.5, ty=17, lx=4.0, rx=11.5, by=25, clip_bowl=lower_clip)
    draw_artichoke_scale(img, tx=25.5, ty=17, lx=19.5, rx=27.0, by=25, clip_bowl=lower_clip)
    draw_artichoke_scale(img, tx=12.0, ty=18, lx=7.5, rx=16.5, by=25, clip_bowl=lower_clip)
    draw_artichoke_scale(img, tx=19.0, ty=18, lx=14.5, rx=23.5, by=25, clip_bowl=lower_clip)

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-garden-rhubarb-leaf-barrow (48x32)
# ---------------------------------------------------------------------------
def draw_stalk_bezier(
    img: Image.Image,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    r_start: float,
    r_end: float,
    ramp: str,
    dark_bias: float = 0.0,
) -> None:
    samples: list[tuple[float, float, float, float, float]] = []
    steps = 90
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        cx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        cy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = max(1e-5, math.hypot(tx, ty))
        # Upward-left normal
        nx, ny = ty / tlen, -tx / tlen
        if ny > 0:
            nx, ny = -nx, -ny
        rad = r_start + (r_end - r_start) * t
        samples.append((cx, cy, nx, ny, rad))

    min_x = max(0, int(min(s[0] - s[4] - 2 for s in samples)))
    max_x = min(img.width - 1, int(max(s[0] + s[4] + 2 for s in samples)))
    min_y = max(0, int(min(s[1] - s[4] - 2 for s in samples)))
    max_y = min(img.height - 1, int(max(s[1] + s[4] + 2 for s in samples)))

    interior: dict[tuple[int, int], int] = {}
    outline: set[tuple[int, int]] = set()

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            best_d = 999.0
            best_s = samples[0]
            for s in samples:
                d = math.hypot(x - s[0], y - s[1])
                if d < best_d:
                    best_d = d
                    best_s = s
            cx, cy, nx, ny, rad = best_s
            if best_d <= rad:
                # Offset along normal toward top-left
                off = ((x - cx) * nx + (y - cy) * ny) / max(0.5, rad)
                val = 2.8 + 1.45 * off - dark_bias
                max_idx = len(PALETTE_RGBA[ramp]) - 1
                sh = max(1, min(max_idx, int(round(val))))
                interior[(x, y)] = sh
            elif best_d <= rad + 0.95:
                outline.add((x, y))

    for (x, y) in outline:
        if (x, y) not in interior:
            put_px(img, x, y, C(ramp, 0))
    for (x, y), sh in interior.items():
        put_px(img, x, y, C(ramp, sh))


def draw_rhubarb_leaf_barrow() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Contact shadows on ground: under both resting stalk handle ends & wooden wheel
    # Far handle contact shadow (left-upper ground touch)
    fill_ellipse(img, 5.5, 21.3, 3.4, 1.1, C("pavement", 0))
    fill_ellipse(img, 5.2, 21.1, 2.1, 0.8, C("ink", 0))
    # Near handle contact shadow (left-lower ground touch)
    fill_ellipse(img, 4.8, 28.5, 4.0, 1.3, C("pavement", 0))
    fill_ellipse(img, 4.4, 28.3, 2.6, 0.9, C("ink", 0))
    # Solid wooden wheel contact shadow (right-lower ground touch)
    fill_ellipse(img, 35.5, 29.3, 7.2, 1.5, C("pavement", 0))
    fill_ellipse(img, 35.5, 29.1, 5.0, 1.0, C("ink", 0))

    # 2. Far (back) red rhubarb stalk handle resting on ground at (4..6, 19..21)
    draw_stalk_bezier(
        img,
        p0=(4.5, 20.0),
        p1=(10.0, 15.8),
        p2=(16.5, 11.2),
        r_start=1.45,
        r_end=1.2,
        ramp="red",
        dark_bias=0.35,
    )
    # Flared pale-pink cut stalk face on far handle tip
    put_px(img, 4, 19, C("pink", 4))
    put_px(img, 4, 20, C("red", 4))

    # 3. Solid wooden wheel (x=28..41, y=16..29) + wooden axle fork
    # Back wooden strut behind wheel
    draw_stalk_bezier(
        img,
        p0=(27.0, 17.0),
        p1=(30.0, 18.5),
        p2=(33.5, 20.5),
        r_start=1.0,
        r_end=0.9,
        ramp="darkwood",
        dark_bias=0.6,
    )

    # 3/4 cylindrical wooden tire thickness (left edge of wheel)
    w_cx, w_cy, w_rx, w_ry = 36.0, 22.5, 5.2, 6.2
    rim_cx = 34.3
    wheel_mask: dict[tuple[int, int], tuple[str, int]] = {}
    for y in range(15, 30):
        for x in range(28, 43):
            in_front = ((x - w_cx) / w_rx) ** 2 + ((y - w_cy) / w_ry) ** 2 <= 1.0
            in_side = (
                ((x - rim_cx) / w_rx) ** 2 + ((y - w_cy) / w_ry) ** 2 <= 1.0
                and x <= w_cx
            )
            if not (in_front or in_side):
                continue
            if in_front:
                dx = (x - w_cx) / w_rx
                dy = (y - w_cy) / w_ry
                r2 = dx * dx + dy * dy
                # Solid wooden disc wheel: outer wooden rim + fitted vertical wood planks
                if r2 >= 0.64:
                    # Beveled wooden rim ring
                    lit = 4.3 - 1.5 * dx - 1.5 * dy
                    sh = max(1, min(6, int(round(lit))))
                else:
                    # Solid planked disc face (no spokes/holes)
                    lit = 3.9 - 1.15 * dx - 1.15 * dy
                    sh = max(2, min(5, int(round(lit))))
                    # Vertical fitted board plank seams at x=34 and x=38
                    if x in (34, 38):
                        sh = max(1, sh - 2)
                    elif x in (35, 39):
                        sh = min(6, sh + 1)
                wheel_mask[(x, y)] = ("front", sh)
            else:
                # Visible 3/4 wooden rim thickness on left side
                dy = (y - w_cy) / w_ry
                sh = max(2, min(5, int(round(4.1 - 1.5 * dy))))
                wheel_mask[(x, y)] = ("side", sh)

    for (x, y), (part, sh) in wheel_mask.items():
        is_outer = (
            (x - 1, y) not in wheel_mask
            or (x + 1, y) not in wheel_mask
            or (x, y - 1) not in wheel_mask
            or (x, y + 1) not in wheel_mask
        )
        if is_outer:
            put_px(img, x, y, C("wood", 0))
        elif part == "front" and (x - 1, y) in wheel_mask and wheel_mask[(x - 1, y)][0] == "side":
            # Crisp rim bevel highlight between cylindrical edge and front disc face
            put_px(img, x, y, C("wood", min(6, sh + 1)))
        else:
            put_px(img, x, y, C("wood", sh))

    # Front wooden axle fork connecting barrow underside to wheel center hub
    draw_stalk_bezier(
        img,
        p0=(25.0, 19.0),
        p1=(30.5, 21.0),
        p2=(35.8, 22.6),
        r_start=1.15,
        r_end=1.0,
        ramp="wood",
        dark_bias=0.1,
    )
    # Raised round wooden hub boss & darkwood axle pin at (36, 23)
    for hy in range(21, 25):
        for hx in range(34, 39):
            hd2 = ((hx - 36.0) / 2.0) ** 2 + ((hy - 22.6) / 2.0) ** 2
            if hd2 <= 1.0:
                if hd2 > 0.58:
                    put_px(img, hx, hy, C("wood", 0))
                else:
                    put_px(img, hx, hy, C("wood", 6 if (hx <= 36 and hy <= 22) else 4))
    put_px(img, 36, 23, C("darkwood", 0))

    # 4. Under-tray crimson stalk support rail (runs under belly toward wheel bracket)
    draw_stalk_bezier(
        img,
        p0=(14.0, 19.2),
        p1=(20.5, 20.8),
        p2=(26.5, 19.8),
        r_start=1.4,
        r_end=1.1,
        ramp="red",
        dark_bias=0.65,
    )

    # 5. Giant cupped rhubarb leaf barrow tray (x=10..45, y=2..22)
    def leaf_y_back(x: float) -> float:
        # Undulating ruffled back margin of giant rhubarb leaf
        if x < 15.0:
            # Upper-left rounded heart lobe curving down to stalk notch
            t = (15.0 - x) / 4.5
            return 3.4 + 4.8 * (t * t)
        elif x <= 35.0:
            t = (x - 15.0) / 20.0
            ruffle = 0.75 * math.sin((x - 15.0) * 0.75)
            return 2.7 + 0.9 * t + ruffle
        else:
            t = (x - 35.0) / 10.5
            ruffle = 0.45 * math.sin((x - 35.0) * 0.9)
            return 3.6 + 6.6 * (t ** 1.35) + ruffle

    def leaf_y_front_rim(x: float) -> float:
        # Front rolled lip of cupped leaf tray (revealing deep top-plane basin above)
        if x < 15.0:
            t = (15.0 - x) / 4.5
            return 13.5 - 1.6 * t
        elif x <= 31.0:
            t = (x - 15.0) / 16.0
            ruffle = 0.55 * math.sin((x - 14.0) * 0.65)
            return 13.5 + 1.7 * math.sin(t * math.pi) + ruffle
        else:
            t = (x - 31.0) / 14.5
            ruffle = 0.4 * math.sin((x - 31.0) * 0.8)
            return 13.5 - 3.3 * (t ** 1.1) + ruffle

    def leaf_y_bottom(x: float) -> float:
        # Deep scooped barrow belly in middle (y~21.6), arching cleanly above wheel (y~16.2)
        if x < 15.0:
            t = (15.0 - x) / 4.5
            return 19.2 - 5.2 * (t ** 1.3)
        elif x <= 28.0:
            t = (x - 15.0) / 13.0
            swell = 2.5 * math.sin(t * math.pi)
            lobe = 0.35 * math.sin((x - 15.0) * 0.9)
            return 19.2 + swell - 1.1 * t + lobe
        elif x <= 41.0:
            # Arches smoothly over the solid wooden wheel
            t = (x - 28.0) / 13.0
            arch = 1.9 * math.sin(t * math.pi)
            return 18.1 - 3.3 * t - arch * 0.55
        else:
            t = (x - 41.0) / 4.5
            return 14.8 - 4.5 * (t ** 1.1)

    leaf_pixels: dict[tuple[int, int], str] = {}
    for x in range(10, 46):
        yb = leaf_y_back(x)
        yfr = leaf_y_front_rim(x)
        ybot = max(yfr + 0.5, leaf_y_bottom(x))
        # Subtle cordate notch on left base at y=10..12 where stalks enter
        x_min_here = 10
        if 9 <= int(round((yb + yfr) * 0.5)) <= 12:
            pass
        y_start = int(math.floor(yb))
        y_end = int(math.ceil(ybot))
        for y in range(y_start, y_end + 1):
            if x == 10 and not (11 <= y <= 14):
                continue
            if x == 11 and y < 7:
                continue
            if x == 45 and not (9 <= y <= 12):
                continue
            if y <= int(round(yfr)):
                leaf_pixels[(x, y)] = "inside"
            else:
                leaf_pixels[(x, y)] = "outside"

    # Shade inside cupped basin & sculpted bullate front wall
    for (x, y), zone in leaf_pixels.items():
        is_outline = (
            (x - 1, y) not in leaf_pixels
            or (x + 1, y) not in leaf_pixels
            or (x, y - 1) not in leaf_pixels
            or (x, y + 1) not in leaf_pixels
        )
        if is_outline:
            put_px(img, x, y, C("foliage", 0))
            continue

        yb = leaf_y_back(x)
        yfr = leaf_y_front_rim(x)
        ybot = max(yfr + 1.0, leaf_y_bottom(x))
        gx = (x - 10.0) / 35.0

        if zone == "inside":
            # Concave basin: deep shaded hollow on left/floor, lit slope on right/upper rim
            depth = (y - yb) / max(1.0, yfr - yb)
            pucker = 0.45 * math.sin((x - 13.0) * 0.85 + y * 0.25)
            if y <= yb + 1.6:
                # Top-left sunlight catching the ruffled back margin
                val = 4.6 - 0.8 * gx + pucker * 0.4
            else:
                # Concave cup: left inner wall faces away from top-left light, right faces toward
                val = 1.45 + 2.35 * gx - 0.85 * math.sin(depth * math.pi) + pucker
            sh = max(1, min(5, int(round(val))))
            put_px(img, x, y, C("foliage", sh))
        else:
            # Rolled front lip + convex puckered front outer wall
            vt = (y - yfr) / max(1.0, ybot - yfr)
            lobe_wave = math.sin((x - 13.0) * 0.72)
            if y <= yfr + 1.4:
                # Bright rolled front lip of the giant leaf
                val = 5.6 - 1.35 * gx + 0.45 * lobe_wave
                sh = max(3, min(6, int(round(val))))
            else:
                # Outer convex front wall shading down into lower belly & right side
                val = 4.15 - 1.35 * gx - 1.65 * vt + 0.55 * lobe_wave
                sh = max(1, min(5, int(round(val))))
            put_px(img, x, y, C("foliage", sh))

    # Signature branching rhubarb veins inside the cupped top plane (red -> pink -> pale green)
    def draw_vein(pts: list[tuple[int, int]], thick_start: bool = False) -> None:
        total = len(pts)
        for idx, (vx, vy) in enumerate(pts):
            if leaf_pixels.get((vx, vy)) != "inside":
                continue
            # Keep 1px inside outline untouched
            if (vx, vy - 1) not in leaf_pixels or (vx + 1, vy) not in leaf_pixels:
                continue
            prog = idx / max(1, total - 1)
            if prog < 0.38:
                col = C("red", 4 if prog < 0.18 else 3)
            elif prog < 0.65:
                col = C("pink", 3) if prog < 0.52 else C("foliage", 5)
            else:
                col = C("foliage", 6 if prog < 0.85 else 5)
            put_px(img, vx, vy, col)
            if thick_start and prog < 0.32 and leaf_pixels.get((vx, vy + 1)) == "inside":
                put_px(img, vx, vy + 1, C("red", 2))
            elif leaf_pixels.get((vx, vy + 1)) == "inside" and prog < 0.75:
                # Subtle 1px shadow beside raised leaf rib
                cur = get_px(img, vx, vy + 1)
                if cur in (C("foliage", 3), C("foliage", 4)):
                    put_px(img, vx, vy + 1, C("foliage", 2))

    # Central rhubarb midrib from stalk base (13, 11) across basin to (41, 9)
    midrib = [
        (13, 11), (14, 11), (15, 11), (16, 11), (17, 10), (18, 10), (19, 10),
        (20, 10), (21, 10), (22, 10), (23, 9), (24, 9), (25, 9), (26, 9),
        (27, 9), (28, 9), (29, 9), (30, 9), (31, 9), (32, 9), (33, 9),
        (34, 9), (35, 9), (36, 9), (37, 9), (38, 9), (39, 9), (40, 9), (41, 9),
    ]
    draw_vein(midrib, thick_start=True)
    # Branching upper lateral veins
    draw_vein([(16, 10), (17, 9), (18, 8), (19, 7), (20, 6), (21, 5), (22, 5)])
    draw_vein([(22, 9), (23, 8), (24, 7), (25, 6), (27, 5), (29, 5)])
    draw_vein([(29, 9), (31, 8), (33, 7), (35, 6), (37, 6)])
    # Branching lower lateral veins curving up the front inner wall
    draw_vein([(18, 11), (20, 12), (22, 13), (24, 13)])
    draw_vein([(26, 10), (28, 11), (30, 12), (32, 12)])

    # Reddish-crimson petiole junction flush on outer left base of leaf where stalk meets blade
    for rx_p, ry_p, r_sh in (
        (13, 16, 3), (14, 16, 3), (15, 17, 2), (16, 18, 2), (14, 17, 3), (17, 18, 1),
    ):
        if leaf_pixels.get((rx_p, ry_p)) == "outside":
            put_px(img, rx_p, ry_p, C("red", r_sh))

    # 6. Near (front) red rhubarb stalk handle emerging from lower-left leaf base to rest on ground
    draw_stalk_bezier(
        img,
        p0=(3.2, 27.2),
        p1=(9.0, 23.2),
        p2=(15.2, 18.2),
        r_start=1.75,
        r_end=1.45,
        ramp="red",
        dark_bias=0.0,
    )
    # Crisp bright crimson ridge highlight & flared pale-pink cut stalk base resting on ground
    for hx, hy in ((5, 25), (6, 24), (7, 23), (8, 22), (10, 21), (11, 20)):
        put_px(img, hx, hy, C("red", 5))
    put_px(img, 2, 27, C("red", 0))
    put_px(img, 3, 26, C("pink", 4))
    put_px(img, 3, 27, C("pink", 3))
    put_px(img, 4, 27, C("red", 4))

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-garden-braided-garlic-crown (32x16)
# ---------------------------------------------------------------------------
def draw_small_garlic_bulb(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    right_side_shadow: float = 0.0,
) -> None:
    mask: set[tuple[int, int]] = set()
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Slightly wider lower bulb cheeks, tapered upper neck
            w_mod = 1.0 + 0.14 * dy
            if (dx / max(0.6, w_mod)) ** 2 + dy * dy <= 1.0:
                if 0 <= x < img.width and 0 <= y < img.height:
                    mask.add((x, y))
    for (x, y) in mask:
        edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        if edge:
            put_px(img, x, y, C("cream", 0))
        else:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            val = 4.9 - 1.2 * dx - 1.1 * dy - right_side_shadow
            sh = max(2, min(6, int(round(val))))
            put_px(img, x, y, C("cream", sh))
            if sh == 6 and dx < -0.15 and dy < -0.1:
                put_px(img, x, y, C("white", 6))


def draw_large_front_garlic(
    img: Image.Image,
    x0: int,
    x1: int,
    y_top: int,
    y_bot: int,
    light_shift: float = 0.0,
) -> None:
    cx = (x0 + x1) * 0.5
    half_w = (x1 - x0) * 0.5
    h = max(1, y_bot - y_top)
    mask: set[tuple[int, int]] = set()

    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h
        if y == y_top:
            # Papery braided neck apex
            nx0 = int(math.floor(cx - 0.6))
            nx1 = int(math.ceil(cx + 0.6))
            for x in range(nx0, nx1 + 1):
                mask.add((x, y))
            continue
        # Plump garlic silhouette: broad rounded lower belly with 3-clove bottom contour
        profile = math.sin(min(1.0, t * 1.12) * math.pi * 0.84)
        cur_hw = max(1.1, half_w * (0.35 + 0.72 * profile))
        lx = int(round(cx - cur_hw))
        rx = int(round(cx + cur_hw))
        for x in range(lx, rx + 1):
            # Slight bottom corner rounding on outermost columns
            if y == y_bot and (x == lx or x == rx):
                continue
            if 0 <= x < img.width and 0 <= y < img.height:
                mask.add((x, y))

    for (x, y) in mask:
        edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        if edge:
            put_px(img, x, y, C("cream", 0))
            continue

        u = (x - cx) / max(1.0, half_w)  # -1..1
        t = (y - y_top) / h  # 0..1

        # Clove division vertical creases separating 3 plump front cloves
        is_left_crease = abs(u + 0.34) < 0.14 and t >= 0.38
        is_right_crease = abs(u - 0.34) < 0.14 and t >= 0.38

        if is_left_crease or is_right_crease:
            put_px(img, x, y, C("kinari", 1) if (u > 0 or t > 0.68) else C("cream", 2))
            continue

        # Top dome plane (upper 40% of bulb) + plump front clove faces
        val = 5.35 - 1.25 * u - 1.25 * t + light_shift
        if t < 0.42 and u < 0.25:
            val += 0.55
        sh = max(2, min(6, int(round(val))))
        put_px(img, x, y, C("cream", sh))
        if sh == 6 and t <= 0.38 and u <= 0.05 and light_shift >= -0.2:
            put_px(img, x, y, C("white", 6))


def draw_root_tuft(img: Image.Image, cx: float, base_y: int, is_hero: bool = False) -> None:
    # Dark basal root plate facing forward on lower-front of garlic bulb
    bx0 = int(math.floor(cx - (1.2 if is_hero else 0.8)))
    bx1 = int(math.ceil(cx + (1.2 if is_hero else 0.8)))
    for x in range(bx0, bx1 + 1):
        put_px(img, x, base_y, C("cedar", 1))

    # Bristly tan root whiskers fanning forward
    if is_hero:
        # Center largest bulb tuft (x=13..18, y=12..15)
        whiskers = [
            (int(cx - 1.5), base_y + 1, C("cedar", 5)),
            (int(cx - 2.5), base_y + 2, C("cedar", 4)),
            (int(cx - 0.5), base_y + 1, C("cedar", 6)),
            (int(cx - 1.5), base_y + 2, C("cedar", 5)),
            (int(cx - 0.5), base_y + 2, C("cedar", 4)),
            (int(cx + 0.5), base_y + 1, C("cedar", 5)),
            (int(cx + 0.5), base_y + 2, C("cedar", 3)),
            (int(cx + 1.5), base_y + 1, C("cedar", 3)),
            (int(cx + 1.5), base_y + 2, C("cedar", 2)),
            (int(cx + 2.5), base_y + 2, C("cedar", 2)),
        ]
        outline_pts = [
            (int(cx - 2.5), base_y + 1),
            (int(cx + 2.5), base_y + 1),
            (int(cx - 1.5), base_y + 3),
            (int(cx - 0.5), base_y + 3),
            (int(cx + 0.5), base_y + 3),
            (int(cx + 1.5), base_y + 3),
        ]
    else:
        whiskers = [
            (int(round(cx - 1)), base_y + 1, C("cedar", 5)),
            (int(round(cx - 1)), base_y + 2, C("cedar", 4)),
            (int(round(cx)), base_y + 1, C("cedar", 5)),
            (int(round(cx)), base_y + 2, C("cedar", 3)),
            (int(round(cx + 1)), base_y + 1, C("cedar", 3)),
            (int(round(cx + 1)), base_y + 2, C("cedar", 2)),
        ]
        outline_pts = [
            (int(round(cx - 2)), base_y + 2),
            (int(round(cx + 2)), base_y + 2),
        ]

    for ox, oy in outline_pts:
        if 0 <= oy < img.height:
            put_px(img, ox, oy, C("cedar", 0))
    for wx, wy, wcol in whiskers:
        if 0 <= wy < img.height:
            put_px(img, wx, wy, wcol)


def draw_braided_garlic_crown() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Outer soft contact shadows under side braids and front three large bulbs
    for x in range(2, 30):
        if 2 <= x <= 6 or 25 <= x <= 29:
            put_px(img, x, 11, C("pavement", 0))
            if 3 <= x <= 6 or 25 <= x <= 28:
                put_px(img, x, 12, C("pavement", 0))
        if 5 <= x <= 26:
            put_px(img, x, 14, C("ink", 0))
            if 6 <= x <= 25:
                put_px(img, x, 15, C("pavement", 0))
            if 11 <= x <= 20:
                put_px(img, x, 15, C("ink", 0))

    # 2. Thick elliptical golden-straw garlic stalk braid circling a clear center patch
    braid_mask: set[tuple[int, int]] = set()
    for y in range(0, 13):
        for x in range(1, 31):
            od = ((x - 15.5) / 14.6) ** 2 + ((y - 6.4) / 6.3) ** 2
            id_ = ((x - 15.5) / 7.8) ** 2 + ((y - 6.2) / 2.3) ** 2
            if od <= 1.0 and id_ >= 1.0:
                braid_mask.add((x, y))

    for (x, y) in braid_mask:
        edge = (
            (x - 1, y) not in braid_mask
            or (x + 1, y) not in braid_mask
            or (x, y - 1) not in braid_mask
            or (x, y + 1) not in braid_mask
        )
        if edge:
            put_px(img, x, y, C("straw", 0))
        else:
            gx = (x - 15.5) / 14.5
            # Diagonal interlocking 3-strand braid pattern
            twist = (x + y * 2) % 4
            if twist == 0:
                sh = 1 if gx > 0.2 else 2
            elif twist == 1:
                sh = 3 if gx > 0.3 else 4
            elif twist == 2:
                sh = 4 if gx > 0.25 else 5
            else:
                sh = 2 if gx > 0.2 else 3
            put_px(img, x, y, C("straw", sh))

    # 3. Smaller ivory garlic bulbs woven along the back & curved sides of the crown
    # Back arc bulbs
    draw_small_garlic_bulb(img, cx=9.5, cy=2.0, rx=2.2, ry=1.9, right_side_shadow=0.1)
    draw_small_garlic_bulb(img, cx=13.5, cy=1.8, rx=2.2, ry=1.8, right_side_shadow=0.15)
    draw_small_garlic_bulb(img, cx=17.5, cy=1.8, rx=2.2, ry=1.8, right_side_shadow=0.25)
    draw_small_garlic_bulb(img, cx=21.5, cy=2.0, rx=2.2, ry=1.9, right_side_shadow=0.4)

    # Braided straw crossovers tying back bulbs together
    for bx, by, bsh in (
        (11, 1, 4), (11, 2, 3), (15, 1, 4), (15, 2, 3), (19, 1, 3), (19, 2, 2),
    ):
        put_px(img, bx, by, C("straw", bsh))

    # Left & Right curved side bulbs
    draw_small_garlic_bulb(img, cx=5.2, cy=4.5, rx=2.5, ry=2.2, right_side_shadow=0.0)
    draw_small_garlic_bulb(img, cx=25.8, cy=4.5, rx=2.5, ry=2.2, right_side_shadow=0.55)
    draw_small_garlic_bulb(img, cx=3.8, cy=7.8, rx=2.7, ry=2.5, right_side_shadow=0.05)
    draw_small_garlic_bulb(img, cx=27.2, cy=7.8, rx=2.7, ry=2.5, right_side_shadow=0.65)

    # Small side tan root hints on outer-side bulbs
    put_px(img, 1, 9, C("cedar", 4))
    put_px(img, 2, 10, C("cedar", 3))
    put_px(img, 30, 9, C("cedar", 2))
    put_px(img, 29, 10, C("cedar", 2))

    # 4. Enforce clear central patch of ground (alpha=0) + 1px inner contact shadow under back rim
    for x in range(10, 22):
        put_px(img, x, 4, C("ink", 0) if 12 <= x <= 19 else C("pavement", 0))
    for y in (5, 6, 7):
        x_left = 10 if y == 5 else (9 if y == 6 else 11)
        x_right = 21 if y == 5 else (22 if y == 6 else 20)
        for x in range(x_left, x_right + 1):
            img.putpixel((x, y), (0, 0, 0, 0))
    # Inner contact shadow at ends of oval opening
    put_px(img, 9, 5, C("pavement", 0))
    put_px(img, 22, 5, C("pavement", 0))

    # 5. Front braided straw ties linking the necks of the 3 large front bulbs
    for sx, sy, ssh in (
        (4, 10, 3), (5, 10, 4), (5, 11, 2),
        (11, 8, 4), (12, 8, 3), (11, 9, 3),
        (19, 8, 3), (20, 8, 2), (20, 9, 2),
        (26, 10, 2), (27, 10, 2), (26, 11, 1),
    ):
        put_px(img, sx, sy, C("straw", ssh))

    # 6. Largest three ivory garlic bulbs & their tan root tufts facing forward
    # Left large front bulb (7x8 px) + tan root tuft
    draw_large_front_garlic(img, x0=5, x1=11, y_top=6, y_bot=13, light_shift=0.15)
    draw_root_tuft(img, cx=8.0, base_y=12, is_hero=False)

    # Right large front bulb (7x8 px) + tan root tuft
    draw_large_front_garlic(img, x0=20, x1=26, y_top=6, y_bot=13, light_shift=-0.35)
    draw_root_tuft(img, cx=23.0, base_y=12, is_hero=False)

    # Center largest hero bulb (8x9 px, overlapping 1px in front) + forward tan root tuft
    draw_large_front_garlic(img, x0=12, x1=19, y_top=6, y_bot=14, light_shift=0.05)
    draw_root_tuft(img, cx=15.5, base_y=12, is_hero=True)

    return img


# ---------------------------------------------------------------------------
# Validation & CLI Entrypoint
# ---------------------------------------------------------------------------
def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    sprite_id: str,
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_pixels = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_pixels == 0:
        raise ValueError(f"{sprite_id}: image contains no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-garden-artichoke-birdfeeder", (32, 32), draw_artichoke_birdfeeder()),
        ("fa-garden-rhubarb-leaf-barrow", (48, 32), draw_rhubarb_leaf_barrow()),
        ("fa-garden-braided-garlic-crown", (32, 16), draw_braided_garlic_crown()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()