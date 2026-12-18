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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(code) for shades in PALETTE.values() for code in shades
}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def new_layer(w: int = 32, h: int = 32) -> Image.Image:
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def get_a(img: Image.Image, x: int, y: int) -> int:
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))[3]
    return 0


def hspan(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def draw_line(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]
) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_ellipse(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col: tuple[int, int, int, int],
) -> None:
    for y in range(img.height):
        for x in range(img.width):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(img, x, y, col)


def fill_poly(
    img: Image.Image,
    pts: list[tuple[int, int]],
    col: tuple[int, int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    draw.polygon(pts, fill=col)


def outline_4(
    layer: Image.Image,
    outline_col: tuple[int, int, int, int],
) -> Image.Image:
    out = layer.copy()
    w, h = layer.size
    for y in range(h):
        for x in range(w):
            if get_a(layer, x, y) == 0:
                if (
                    get_a(layer, x - 1, y) == 255
                    or get_a(layer, x + 1, y) == 255
                    or get_a(layer, x, y - 1) == 255
                    or get_a(layer, x, y + 1) == 255
                ):
                    out.putpixel((x, y), outline_col)
            elif x == 0 or x == w - 1 or y == 0 or y == h - 1:
                out.putpixel((x, y), outline_col)
    return out


def composite(dst: Image.Image, src: Image.Image) -> None:
    w, h = dst.size
    for y in range(h):
        for x in range(w):
            px = src.getpixel((x, y))
            if px[3] == 255:
                dst.putpixel((x, y), px)


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected (32, 32), got {img.size}")
    opaque = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: illegal color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque < 300:
        raise ValueError(f"{sprite_id}: sprite coverage too small ({opaque} px)")


# ---------------------------------------------------------------------------
# Sprite 1: fa-wild-yellow-iris-pods (32x32)
# "A fan of broad sword-shaped leaves frames one yellow iris bloom and a thick
#  green seed pod bent sideways over the front leaves.."
# ---------------------------------------------------------------------------
def draw_sword_leaf(
    dst: Image.Image,
    p0: tuple[float, float],
    pm: tuple[float, float],
    p1: tuple[float, float],
    half_w: float,
    bright_front: bool = False,
) -> None:
    layer = new_layer()
    steps = 56
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2.0 * mt * t * pm[0] + t * t * p1[0]
        by = mt * mt * p0[1] + 2.0 * mt * t * pm[1] + t * t * p1[1]

        tx = 2.0 * mt * (pm[0] - p0[0]) + 2.0 * t * (p1[0] - pm[0])
        ty = 2.0 * mt * (pm[1] - p0[1]) + 2.0 * t * (p1[1] - pm[1])
        tlen = math.hypot(tx, ty) or 1.0
        ux, uy = tx / tlen, ty / tlen

        # Normal oriented toward top-left light (-0.707, -0.707)
        nx, ny = -uy, ux
        if nx * (-0.707) + ny * (-0.707) < 0.0:
            nx, ny = -nx, -ny

        if t < 0.62:
            w = half_w * (0.78 + 0.28 * math.sin((t / 0.62) * (math.pi * 0.65)))
        else:
            u = (t - 0.62) / 0.38
            w = half_w * (1.03 * (1.0 - u ** 1.3))

        s = -w
        while s <= w + 0.01:
            px = int(round(bx + nx * s))
            py = int(round(by + ny * s))
            if 1 <= px <= 30 and 1 <= py <= 29:
                if t < 0.16:
                    col = C("green", 1) if s < 0 else C("green", 2)
                elif abs(s) <= 0.38 and 0.18 < t < 0.86:
                    # Sword leaf central midrib & top-plane highlight
                    if bright_front and 0.28 < t < 0.72:
                        col = C("green", 5)
                    else:
                        col = C("green", 4)
                elif s > 0.0:
                    # Upper / top-left lit blade plane (3/4 top surface)
                    if bright_front and 0.25 < t < 0.75:
                        col = C("green", 4)
                    elif 0.30 < t < 0.72 and s > 0.45 * max(w, 0.5):
                        col = C("green", 4)
                    else:
                        col = C("green", 3)
                else:
                    # Lower / right shaded blade face
                    if s < -0.55 * max(w, 0.5) or (bright_front and t > 0.78):
                        col = C("green", 1)
                    else:
                        col = C("green", 2)
                put(layer, px, py, col)
            s += 0.22

    # Ensure sharp pointed sword tip pixel inside outline
    put(layer, int(round(p1[0])), int(round(p1[1])), C("green", 3))
    outlined = outline_4(layer, C("green", 0))
    composite(dst, outlined)


def make_wild_yellow_iris_pods() -> Image.Image:
    canvas = new_layer()

    # 1. Soft opaque contact shadow & earthy basal clump on ground
    fill_ellipse(canvas, 15.5, 28.2, 11.2, 2.2, C("soil", 0))
    fill_ellipse(canvas, 15.5, 28.0, 8.8, 1.6, C("ink", 0))
    for px, py in [(6, 27), (7, 29), (24, 29), (25, 27), (15, 30)]:
        put(canvas, px, py, C("soil", 1))

    # 2. Back fan of broad sword-shaped leaves framing bloom & pod
    draw_sword_leaf(canvas, (13, 25), (6, 17), (2, 10), 2.1, bright_front=False)
    draw_sword_leaf(canvas, (18, 25), (25, 16), (29, 9), 2.15, bright_front=False)
    draw_sword_leaf(canvas, (14, 24), (8, 12), (5, 2), 2.15, bright_front=False)
    draw_sword_leaf(canvas, (17, 24), (21, 11), (24, 3), 2.2, bright_front=False)
    draw_sword_leaf(canvas, (15, 23), (15, 10), (15, 2), 2.15, bright_front=True)

    # 3. Front broad sword leaves arching outward & forward in 3/4 view
    draw_sword_leaf(canvas, (13, 25), (7, 24), (2, 26), 2.15, bright_front=True)
    draw_sword_leaf(canvas, (17, 25), (23, 23), (29, 25), 2.35, bright_front=True)
    draw_sword_leaf(canvas, (15, 24), (16, 26), (17, 29), 2.55, bright_front=True)

    # 4. Flower stem & green spathe bract rising to the yellow iris bloom
    stem_layer = new_layer()
    for sx, sy in [(14, 24), (14, 23), (13, 22), (13, 21), (13, 20), (12, 19), (12, 18), (12, 17), (12, 16)]:
        put(stem_layer, sx, sy, C("foliage", 4))
        put(stem_layer, sx + 1, sy, C("foliage", 2))
    # Clasping spathe bract under bloom
    put(stem_layer, 11, 16, C("foliage", 5))
    put(stem_layer, 11, 17, C("foliage", 4))
    put(stem_layer, 13, 16, C("foliage", 3))
    composite(canvas, outline_4(stem_layer, C("foliage", 0)))

    # 5. One Yellow Iris Bloom (3/4 top-down: cupped upright standards + 3 drooping falls)
    bloom = new_layer()
    Y1, Y2, Y3, Y4, Y5 = (
        C("yellow", 1),
        C("yellow", 2),
        C("yellow", 3),
        C("yellow", 4),
        C("yellow", 5),
    )
    O3 = C("orange", 3)

    # Upright domed standards (visible 3/4 crown top plane)
    standard_rows = {
        6: [(11, Y5), (12, Y5), (13, Y4)],
        7: [(10, Y5), (11, Y5), (12, Y4), (13, Y4), (14, Y3)],
        8: [(10, Y5), (11, Y4), (12, Y2), (13, Y4), (14, Y3)],
        9: [(10, Y4), (11, Y4), (12, Y2), (13, Y3), (14, Y2)],
        10: [(11, Y4), (12, Y3), (13, Y3)],
    }
    for ry, items in standard_rows.items():
        for rx, col in items:
            put(bloom, rx, ry, col)

    # Left drooping fall petal
    left_fall = {
        10: [(8, Y5), (9, Y5), (10, Y4)],
        11: [(7, Y5), (8, Y4), (9, O3), (10, Y3)],
        12: [(6, Y4), (7, Y4), (8, Y4), (9, Y3)],
        13: [(6, Y4), (7, Y3), (8, Y2)],
        14: [(7, Y2)],
    }
    for ry, items in left_fall.items():
        for rx, col in items:
            put(bloom, rx, ry, col)

    # Right drooping fall petal (shaded slightly right)
    right_fall = {
        10: [(14, Y4), (15, Y4), (16, Y3)],
        11: [(14, Y3), (15, O3), (16, Y3), (17, Y2)],
        12: [(15, Y3), (16, Y3), (17, Y2), (18, Y2)],
        13: [(16, Y2), (17, Y2), (18, Y1)],
        14: [(17, Y1)],
    }
    for ry, items in right_fall.items():
        for rx, col in items:
            put(bloom, rx, ry, col)

    # Front-center broad drooping fall petal (3/4 foreground petal)
    front_fall = {
        11: [(11, Y5), (12, Y5), (13, Y4)],
        12: [(10, Y5), (11, Y4), (12, O3), (13, Y4), (14, Y3)],
        13: [(10, Y4), (11, Y4), (12, O3), (13, Y3), (14, Y2)],
        14: [(10, Y4), (11, Y4), (12, Y3), (13, Y3), (14, Y2)],
        15: [(10, Y3), (11, Y3), (12, Y3), (13, Y2), (14, Y1)],
        16: [(11, Y2), (12, Y2), (13, Y1)],
    }
    for ry, items in front_fall.items():
        for rx, col in items:
            put(bloom, rx, ry, col)

    # Internal petal overlap shadow creases
    put(bloom, 10, 11, Y2)
    put(bloom, 14, 11, Y1)
    composite(canvas, outline_4(bloom, C("yellow", 0)))

    # 6. Cast shadow onto the front leaves directly under the bent seed pod
    for sx in range(16, 28):
        for sy in range(22, 26):
            if get_a(canvas, sx, sy) == 255:
                cur = canvas.getpixel((sx, sy))[:3]
                if cur in (
                    hex_to_rgb(PALETTE["green"][2]),
                    hex_to_rgb(PALETTE["green"][3]),
                    hex_to_rgb(PALETTE["green"][4]),
                    hex_to_rgb(PALETTE["green"][5]),
                ):
                    put(canvas, sx, sy, C("green", 1))

    # 7. Thick Green Seed Pod bent sideways over the front leaves
    pod = new_layer()
    F1, F2, F3, F4, F5, F6 = (
        C("foliage", 1),
        C("foliage", 2),
        C("foliage", 3),
        C("foliage", 4),
        C("foliage", 5),
        C("foliage", 6),
    )

    # Curved pedicel stalk rising from clump center and bending right over front leaves
    for sx, sy, c_top, c_shd in [
        (15, 24, F4, F2),
        (15, 23, F4, F2),
        (15, 22, F4, F2),
        (15, 21, F5, F3),
        (16, 20, F5, F3),
        (16, 19, F5, F3),
    ]:
        put(pod, sx, sy, c_top)
        put(pod, sx + 1, sy, c_shd)

    # Plump 3-lobed cylindrical capsule arched sideways (x=17..28, y=17..22)
    # Columns specify (y_top, y_bot) of interior capsule body
    pod_cols = {
        17: (18, 21),
        18: (17, 21),
        19: (17, 21),
        20: (17, 21),
        21: (17, 21),
        22: (17, 22),
        23: (17, 22),
        24: (18, 22),
        25: (18, 22),
        26: (18, 22),
        27: (19, 22),
        28: (20, 21),
    }
    for px, (yt, yb) in pod_cols.items():
        h = yb - yt + 1
        for py in range(yt, yb + 1):
            rel = py - yt
            if rel == 0:
                # Visible 3/4 top plane of seed pod
                col = F6 if 19 <= px <= 23 else F5
            elif rel == 1:
                # Lower half of lit top plane with subtle seed-chamber swells
                if px in (19, 21, 23):
                    col = F6
                elif px <= 25:
                    col = F5
                else:
                    col = F4
            elif rel == 2 and h >= 5:
                # Longitudinal capsule valve rib seam
                col = F3 if px in (20, 22, 24) else F4
            elif py == yb:
                # Rounded shaded bottom-front belly
                col = F1 if px >= 23 else F2
            else:
                col = F2 if px >= 25 else F3
            put(pod, px, py, col)

    # Botanical calyx remnant ring at pod base & dried beak tip at nose
    put(pod, 17, 18, C("straw", 3))
    put(pod, 17, 19, C("straw", 2))
    put(pod, 29, 21, C("straw", 2))

    composite(canvas, outline_4(pod, C("foliage", 0)))
    return canvas


# ---------------------------------------------------------------------------
# Sprite 2: fa-stone-pinecone-cradle (32x32)
# "A fat upright pinecone sits tightly between two low slate fins, its stepped
#  brown scales rising well above their smooth blue edges.."
# ---------------------------------------------------------------------------
def paint_cone_scale(
    layer: Image.Image,
    x1: int,
    x2: int,
    y_top: int,
    height: int,
    light: int,
) -> None:
    W1, W2, W3, W4, W5, W6 = (
        C("wood", 1),
        C("wood", 2),
        C("wood", 3),
        C("wood", 4),
        C("wood", 5),
        C("wood", 6),
    )
    C5 = C("cedar", 5)

    if light >= 3:
        top_l, top_r = C5, W6
        mid_l, mid_r = W5, W4
        bot_c = W3
    elif light == 2:
        top_l, top_r = W6, W5
        mid_l, mid_r = W4, W3
        bot_c = W2
    elif light == 1:
        top_l, top_r = W5, W4
        mid_l, mid_r = W3, W2
        bot_c = W1
    else:
        top_l, top_r = W4, W3
        mid_l, mid_r = W2, W1
        bot_c = W1

    mid_x = (x1 + x2) / 2.0
    # Top shelf of jutting scale (3/4 upward-facing scale plane)
    for x in range(x1, x2 + 1):
        put(layer, x, y_top, top_l if x <= mid_x else top_r)

    # Thick woody umbo front face
    if height >= 2:
        for x in range(x1, x2 + 1):
            put(layer, x, y_top + 1, mid_l if x <= mid_x else mid_r)

    # Rounded stepped lower scale lip above dark crevice
    if height >= 3:
        lx1 = x1 + 1 if (x2 - x1) >= 3 else x1
        lx2 = x2 - 1 if (x2 - x1) >= 2 else x2
        for x in range(lx1, lx2 + 1):
            put(layer, x, y_top + 2, bot_c)


def make_stone_pinecone_cradle() -> Image.Image:
    canvas = new_layer()

    # 1. Opaque soft ground contact shadow
    fill_ellipse(canvas, 15.5, 28.2, 13.0, 2.2, C("pavement", 0))
    fill_ellipse(canvas, 15.5, 28.0, 10.4, 1.5, C("ink", 0))

    # 2. Inner cradle pocket shadow between the two low slate fins
    for y in range(20, 28):
        hspan(canvas, 9, 22, y, C("tile", 0))

    # 3. Fat upright pinecone with stepped brown scales & 3/4 spiral crown
    cone = new_layer()
    W0, W1, W3, W4, W5, W6 = (
        C("wood", 0),
        C("wood", 1),
        C("wood", 3),
        C("wood", 4),
        C("wood", 5),
        C("wood", 6),
    )
    C5 = C("cedar", 5)

    # Stepped cone core silhouette (notched between tiers so scale steps read cleanly)
    cone_spans = {
        3: (14, 17),
        4: (11, 20),
        5: (11, 20),
        6: (10, 21),
        7: (11, 20),
        8: (9, 22),
        9: (9, 22),
        10: (10, 21),
        11: (8, 23),
        12: (9, 22),
        13: (10, 21),
        14: (9, 22),
        15: (9, 22),
        16: (10, 21),
        17: (10, 21),
        18: (10, 21),
        19: (10, 21),
        20: (10, 21),
        21: (10, 21),
        22: (10, 21),
        23: (11, 20),
        24: (11, 20),
        25: (11, 20),
        26: (12, 19),
    }
    for y, (x1, x2) in cone_spans.items():
        for x in range(x1, x2 + 1):
            put(cone, x, y, W1 if x < 17 else W0)

    # 3/4 Top-down crown rosette (y=3..7): visible top planes radiating around apex
    put(cone, 14, 3, C5)
    put(cone, 15, 3, W6)
    put(cone, 16, 3, W5)
    put(cone, 17, 3, W4)

    # Left & right upper rosette bracts + dark spiral center pit
    paint_cone_scale(cone, 11, 14, 4, 2, light=3)
    put(cone, 15, 4, W1)
    put(cone, 16, 4, W0)
    paint_cone_scale(cone, 17, 20, 4, 2, light=2)

    # Front crown ring of 3/4 top scales
    paint_cone_scale(cone, 10, 13, 6, 2, light=3)
    paint_cone_scale(cone, 14, 17, 5, 3, light=3)
    paint_cone_scale(cone, 18, 21, 6, 2, light=1)

    # Tier 2 stepped scales (y=8..10, rising high above fins)
    paint_cone_scale(cone, 9, 11, 8, 2, light=3)
    paint_cone_scale(cone, 12, 15, 8, 3, light=3)
    paint_cone_scale(cone, 16, 19, 8, 3, light=2)
    paint_cone_scale(cone, 20, 22, 8, 2, light=1)

    # Tier 3 fattest belly stepped scales (y=11..13, widest protrusion x=8..23)
    paint_cone_scale(cone, 8, 10, 11, 2, light=3)
    paint_cone_scale(cone, 11, 13, 11, 3, light=3)
    paint_cone_scale(cone, 14, 17, 11, 3, light=2)
    paint_cone_scale(cone, 18, 20, 11, 3, light=1)
    paint_cone_scale(cone, 21, 23, 11, 2, light=1)

    # Tier 4 stepped scales (y=14..16, clearing right above the slate fin rims)
    paint_cone_scale(cone, 9, 11, 14, 2, light=3)
    paint_cone_scale(cone, 12, 15, 14, 3, light=2)
    paint_cone_scale(cone, 16, 19, 14, 3, light=2)
    paint_cone_scale(cone, 20, 22, 14, 2, light=1)

    # Tier 5 scales (y=17..19, wedged tightly between the two slate fins)
    paint_cone_scale(cone, 10, 13, 17, 3, light=2)
    paint_cone_scale(cone, 14, 17, 17, 3, light=2)
    paint_cone_scale(cone, 18, 21, 17, 3, light=1)

    # Tier 6 scales (y=20..22, pinched inside cradle)
    paint_cone_scale(cone, 11, 13, 20, 3, light=2)
    paint_cone_scale(cone, 14, 16, 20, 3, light=2)
    paint_cone_scale(cone, 17, 19, 20, 3, light=1)

    # Tier 7 lower base scales (y=23..26, visible in front cleft between fins)
    paint_cone_scale(cone, 11, 13, 23, 3, light=1)
    paint_cone_scale(cone, 14, 17, 23, 3, light=1)
    paint_cone_scale(cone, 18, 19, 23, 3, light=0)
    hspan(cone, 13, 17, 26, W3)

    composite(canvas, outline_4(cone, W0))

    # 4. Two low slate fins with smooth blue edges cradling the fat pinecone tightly
    T0, T1, T2, T3, T4, T5, T6 = (
        C("tile", 0),
        C("tile", 1),
        C("tile", 2),
        C("tile", 3),
        C("tile", 4),
        C("tile", 5),
        C("tile", 6),
    )

    # Left low slate fin (x=2..11, y=15..28; interior y=16..27)
    left_fin = new_layer()
    left_rows = {
        # Smooth 3/4 top bevel plane (smooth blue edge!)
        16: [(4, T6), (5, T6), (6, T6), (7, T5), (8, T5)],
        17: [(3, T6), (4, T5), (5, T5), (6, T5), (7, T5), (8, T4), (9, T4)],
        18: [(3, T5), (4, T5), (5, T4), (6, T4), (7, T4), (8, T4), (9, T3), (10, T3)],
        # Front slate face with smooth cleavage plane
        19: [(2, T4), (3, T4), (4, T3), (5, T3), (6, T3), (7, T3), (8, T2), (9, T2), (10, T2)],
        20: [(2, T4), (3, T3), (4, T3), (5, T3), (6, T3), (7, T2), (8, T2), (9, T2), (10, T1)],
        21: [(2, T3), (3, T3), (4, T4), (5, T4), (6, T3), (7, T2), (8, T2), (9, T1), (10, T1)],
        22: [(2, T3), (3, T3), (4, T3), (5, T3), (6, T4), (7, T2), (8, T2), (9, T1), (10, T1)],
        23: [(2, T3), (3, T2), (4, T2), (5, T2), (6, T2), (7, T2), (8, T1), (9, T1), (10, T1)],
        24: [(2, T2), (3, T2), (4, T2), (5, T2), (6, T2), (7, T1), (8, T1), (9, T1), (10, T1)],
        25: [(3, T2), (4, T2), (5, T2), (6, T1), (7, T1), (8, T1), (9, T1), (10, T1)],
        26: [(3, T2), (4, T1), (5, T1), (6, T1), (7, T1), (8, T1), (9, T1), (10, T1), (11, T1)],
        27: [(4, T1), (5, T1), (6, T1), (7, T1), (8, T1), (9, T1), (10, T1)],
    }
    for ry, items in left_rows.items():
        for rx, col in items:
            put(left_fin, rx, ry, col)
    composite(canvas, outline_4(left_fin, T0))

    # Right low slate fin (x=20..30, y=16..28; interior y=17..27)
    right_fin = new_layer()
    right_rows = {
        # Smooth 3/4 top bevel plane catching top-left light along smooth inner-top blue rim
        17: [(22, T6), (23, T6), (24, T5), (25, T5), (26, T5), (27, T4)],
        18: [(21, T5), (22, T5), (23, T5), (24, T4), (25, T4), (26, T4), (27, T4), (28, T3)],
        19: [(21, T4), (22, T4), (23, T4), (24, T4), (25, T3), (26, T3), (27, T3), (28, T3), (29, T2)],
        # Front & right vertical slate faces (shaded darker on right)
        20: [(21, T3), (22, T3), (23, T3), (24, T3), (25, T2), (26, T2), (27, T2), (28, T1), (29, T1)],
        21: [(21, T3), (22, T3), (23, T2), (24, T2), (25, T2), (26, T2), (27, T1), (28, T1), (29, T1)],
        22: [(21, T2), (22, T3), (23, T3), (24, T2), (25, T2), (26, T1), (27, T1), (28, T1), (29, T1)],
        23: [(21, T2), (22, T2), (23, T2), (24, T3), (25, T2), (26, T1), (27, T1), (28, T1), (29, T1)],
        24: [(21, T2), (22, T2), (23, T2), (24, T2), (25, T1), (26, T1), (27, T1), (28, T1), (29, T1)],
        25: [(21, T2), (22, T2), (23, T1), (24, T1), (25, T1), (26, T1), (27, T1), (28, T1)],
        26: [(20, T1), (21, T1), (22, T1), (23, T1), (24, T1), (25, T1), (26, T1), (27, T1), (28, T1)],
        27: [(21, T1), (22, T1), (23, T1), (24, T1), (25, T1), (26, T1), (27, T1)],
    }
    for ry, items in right_rows.items():
        for rx, col in items:
            put(right_fin, rx, ry, col)
    composite(canvas, outline_4(right_fin, T0))

    return canvas


# ---------------------------------------------------------------------------
# Sprite 3: fa-bracken-under-bark (32x32)
# "A green bracken frond lifts one end of a fallen slab of russet bark,
#  exposing a bright strip of inner wood above the dark ground.."
# ---------------------------------------------------------------------------
def make_bracken_under_bark() -> Image.Image:
    canvas = new_layer()

    # 1. Dark forest-floor ground patch beneath the lifted bark & frond
    ground = new_layer()
    DW0, DW1, DW2 = C("darkwood", 0), C("darkwood", 1), C("darkwood", 2)
    S0, S1, S2 = C("soil", 0), C("soil", 1), C("soil", 2)

    fill_poly(
        ground,
        [(3, 24), (9, 19), (24, 18), (28, 22), (27, 27), (19, 29), (7, 29)],
        S0,
    )
    # Deep pitch-dark ground cavity directly underneath the lifted bark slab
    fill_poly(
        ground,
        [(7, 24), (11, 19), (23, 18), (25, 22), (21, 26), (11, 27)],
        DW0,
    )
    fill_poly(
        ground,
        [(8, 26), (13, 24), (23, 22), (26, 25), (20, 28), (10, 28)],
        DW1,
    )
    # Subtle earthy soil rim highlights along outer foreground ground edge
    for gx, gy, gc in [
        (5, 27, S1),
        (6, 28, S1),
        (8, 28, S2),
        (9, 28, S1),
        (14, 28, DW2),
        (15, 29, S1),
        (16, 29, S2),
        (20, 28, S1),
        (22, 28, S2),
        (25, 26, S1),
        (26, 25, S2),
        (27, 24, S1),
    ]:
        put(ground, gx, gy, gc)
    composite(canvas, outline_4(ground, DW0))

    # 2. Lower bracken stem & basal shoot rooted in dark ground UNDER the lifted bark
    F0, F1, F2, F3, F4, F5, F6 = (
        C("foliage", 0),
        C("foliage", 1),
        C("foliage", 2),
        C("foliage", 3),
        C("foliage", 4),
        C("foliage", 5),
        C("foliage", 6),
    )
    under_frond = new_layer()
    # Small young basal leaflet / curled shoot peeking from under the lifted bark cavity
    for ux, uy, uc in [
        (14, 24, F2),
        (15, 24, F1),
        (14, 23, F4),
        (15, 23, F3),
        (16, 23, F2),
        (15, 22, F4),
        (16, 22, F3),
    ]:
        put(under_frond, ux, uy, uc)
    # Main sturdy green stem emerging from dark ground under the lifted right corner
    for sx, sy, c_l, c_r in [
        (18, 24, F2, F1),
        (19, 23, F3, F1),
        (19, 22, F3, F2),
        (20, 21, F4, F2),
        (21, 20, F4, F2),
        (21, 19, F4, F2),
        (22, 18, F5, F3),
        (22, 17, F5, F3),
    ]:
        put(under_frond, sx, sy, c_l)
        put(under_frond, sx + 1, sy, c_r)
    composite(canvas, outline_4(under_frond, F0))

    # 3. Fallen slab of russet bark tilted upward on right, exposing bright inner wood
    bark_slab = new_layer()
    A0, A1, A2, A3, A4, A5, A6 = (
        C("aka", 0),
        C("aka", 1),
        C("aka", 2),
        C("aka", 3),
        C("aka", 4),
        C("aka", 5),
        C("aka", 6),
    )
    CR4, CR5, CR6 = C("cream", 4), C("cream", 5), C("cream", 6)
    CD0, CD4, CD5 = C("cedar", 0), C("cedar", 4), C("cedar", 5)

    # Per-column (y_back, y_front_rim) defining the broad 3/4 russet bark top plane
    # Left end (x=3..6) rests low on dark ground; right end (x=14..24) is lifted high!
    slab_cols = {
        3: (18, 22),
        4: (16, 23),
        5: (15, 23),
        6: (14, 23),
        7: (13, 22),
        8: (12, 22),
        9: (12, 21),
        10: (11, 20),
        11: (11, 20),
        12: (10, 19),
        13: (10, 18),
        14: (9, 18),
        15: (9, 17),
        16: (9, 17),
        17: (8, 16),
        18: (8, 16),
        19: (8, 15),
        20: (8, 15),
        21: (8, 14),
        22: (9, 14),
        23: (10, 13),
        24: (11, 13),
    }

    for x, (yb, yf) in slab_cols.items():
        for y in range(yb, yf):
            # Diagonal rough bark ridges & dark fissures following tilted grain (x + 2*y)
            grain = (x + 2 * y) % 7
            if y == yb:
                # Top-left lit upper bark bevel
                col = A6 if 6 <= x <= 17 and grain not in (0, 3) else A5
            elif y == yb + 1 and x <= 18:
                col = A5 if grain not in (0, 4) else A3
            elif grain == 0:
                col = A1 if y > yb + 2 else A2
            elif grain == 3:
                col = A2
            elif grain in (1, 5):
                col = A5 if (x + y) % 3 == 0 and y < yf - 1 else A4
            else:
                col = A3
            put(bark_slab, x, y, col)

        # Front russet bark crust lip at y = yf
        put(bark_slab, x, yf, A2 if x >= 8 else A1)

    # Outline the russet bark top slab in dark russet aka[0]
    bark_outlined = outline_4(bark_slab, A0)

    # Paint the exposed BRIGHT STRIP OF INNER WOOD along the lifted front/underside edge (x=7..24)
    inner_wood = new_layer()
    for x in range(7, 25):
        _, yf = slab_cols[x]
        if x in (7, 8):
            # Transition where lifted gap begins opening above dark ground
            put(inner_wood, x, yf + 1, CR4)
            put(inner_wood, x, yf + 2, CD4)
        elif 9 <= x <= 22:
            # Prominent 3px bright golden-cream sapwood/cambium strip exposed above dark ground
            c_top = CR6 if (11 <= x <= 20 and x % 4 != 0) else CR5
            c_mid = CR5 if (x % 3 != 0) else CD5
            c_low = CR4 if (12 <= x <= 19 and x % 2 == 0) else CD5
            put(inner_wood, x, yf + 1, c_top)
            put(inner_wood, x, yf + 2, c_mid)
            if 11 <= x <= 21:
                put(inner_wood, x, yf + 3, c_low)
        else:
            # Lifted right corner inner wood tip (x=23..24) resting on the bracken stem
            put(inner_wood, x, yf + 1, CR5)
            put(inner_wood, x, yf + 2, CD5)

    # Crisp dark wood border separating bright inner wood from the pitch-dark ground below
    inner_outlined = outline_4(inner_wood, CD0)
    # Re-assert crisp russet bark lip right above the bright inner wood strip
    composite(bark_outlined, inner_outlined)
    for x in range(7, 25):
        _, yf = slab_cols[x]
        put(bark_outlined, x, yf, A2 if x % 3 != 0 else A3)
        # Re-assert pure bright inner wood pixels so outline_4 only borders outside
        for dy in (1, 2, 3):
            px_iw = inner_wood.getpixel((x, yf + dy))
            if px_iw[3] == 255:
                put(bark_outlined, x, yf + dy, px_iw)

    # Subtle shadow cast onto upper-right russet bark by the overhanging bracken pinna
    for sx, sy in [(16, 12), (17, 12), (18, 12), (19, 12), (20, 13), (21, 13)]:
        if get_a(bark_outlined, sx, sy) == 255:
            put(bark_outlined, sx, sy, A1)

    composite(canvas, bark_outlined)

    # 4. Upper Green Bracken Frond curling up from under the lifted right end & fanning out
    frond = new_layer()

    # Main arched rachis (stem) wrapping tightly up around the lifted right bark corner (x=23..25)
    rachis_pts = [
        (22, 16, F4, F2),
        (23, 15, F5, F3),
        (24, 14, F5, F3),
        (24, 13, F5, F3),
        (24, 12, F5, F3),
        (24, 11, F5, F3),
        (24, 10, F6, F4),
        (25, 9, F6, F4),
        (25, 8, F6, F4),
        (25, 7, F6, F4),
        (25, 6, F6, F4),
        (25, 5, F6, F5),
        (25, 4, F6, F5),
    ]
    for rx, ry, cl, cr in rachis_pts:
        put(frond, rx, ry, cl)
        if ry >= 9:
            put(frond, rx + 1, ry, cr)

    # Terminal bracken apex (y=2..4)
    for ax, ay, ac in [(25, 2, F6), (25, 3, F6), (24, 3, F5), (26, 3, F4)]:
        put(frond, ax, ay, ac)

    # Lower-left pinna (drapes back over the lifted upper-right russet bark corner, y=9..11)
    ll_pinna = [
        (23, 11, F5), (22, 10, F6), (22, 11, F4),
        (21, 10, F5), (21, 11, F3),
        (20, 9, F6),  (20, 10, F5),
        (19, 9, F6),  (19, 10, F4), (19, 11, F3),
        (18, 9, F5),  (18, 10, F4),
        (17, 9, F6),  (17, 10, F4), (17, 11, F3),
        (16, 9, F5),  (16, 10, F3),
        (15, 9, F4),
    ]
    for px, py, pc in ll_pinna:
        put(frond, px, py, pc)

    # Middle-left pinna (serrated fern wing arching up-left, y=5..7)
    ml_pinna = [
        (24, 7, F5),
        (23, 6, F6), (23, 7, F4),
        (22, 6, F5),
        (21, 5, F6), (21, 6, F5), (21, 7, F3),
        (20, 5, F6), (20, 6, F4),
        (19, 5, F5), (19, 6, F3),
        (18, 5, F4),
    ]
    for px, py, pc in ml_pinna:
        put(frond, px, py, pc)

    # Upper-left pinnalet (y=3..4)
    for px, py, pc in [(24, 4, F6), (23, 4, F6), (22, 4, F5), (23, 3, F5)]:
        put(frond, px, py, pc)

    # Lower-right broad serrated pinna (fanned out right above dark ground, y=14..18)
    lr_pinna = [
        (25, 14, F5), (25, 15, F3),
        (26, 14, F5), (26, 15, F4), (26, 16, F2),
        (27, 15, F5), (27, 16, F3),
        (28, 15, F4), (28, 16, F4), (28, 17, F2),
        (29, 16, F4), (29, 17, F3), (29, 18, F2),
        (30, 17, F3),
    ]
    for px, py, pc in lr_pinna:
        put(frond, px, py, pc)

    # Middle-right serrated pinna (separated by clear open notch from lower-right, y=9..11)
    mr_pinna = [
        (26, 9, F5),  (26, 10, F3),
        (27, 9, F5),  (27, 10, F4), (27, 11, F2),
        (28, 10, F4), (28, 11, F3),
        (29, 10, F4), (29, 11, F2),
        (30, 11, F3),
    ]
    for px, py, pc in mr_pinna:
        put(frond, px, py, pc)

    # Upper-right pinnalet (y=6..7)
    for px, py, pc in [(26, 6, F5), (27, 6, F5), (27, 7, F3), (28, 6, F4), (28, 7, F2)]:
        put(frond, px, py, pc)

    composite(canvas, outline_4(frond, F0))
    return canvas


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-wild-yellow-iris-pods": make_wild_yellow_iris_pods(),
        "fa-stone-pinecone-cradle": make_stone_pinecone_cradle(),
        "fa-bracken-under-bark": make_bracken_under_bark(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()