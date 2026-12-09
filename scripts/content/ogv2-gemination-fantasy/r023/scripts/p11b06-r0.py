import math
import os
import random
import sys
from PIL import Image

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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


def build_valid_rgb_set() -> set[tuple[int, int, int]]:
    valid = set()
    for shades in PALETTE.values():
        for h in shades:
            r, g, b, _ = hex_to_rgba(h)
            valid.add((r, g, b))
    return valid


def draw_contact_shadow(img: Image.Image) -> None:
    px = img.load()
    c_core = hex_to_rgba(PALETTE["ink"][0])
    c_edge = hex_to_rgba(PALETTE["soil"][0])
    for y in range(25, 31):
        for x in range(3, 29):
            d_mid = ((x - 15.5) / 11.2) ** 2 + ((y - 27.8) / 2.3) ** 2
            d_left = ((x - 7.8) / 5.5) ** 2 + ((y - 27.0) / 2.0) ** 2
            d_right = ((x - 22.8) / 5.5) ** 2 + ((y - 27.0) / 2.0) ** 2
            d = min(d_mid, d_left, d_right)
            if d <= 0.56:
                px[x, y] = c_core
            elif d <= 1.0:
                px[x, y] = c_edge


def draw_pointed_leaf(
    img: Image.Image,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    half_w: float,
    light_bias: int = 0,
) -> None:
    w, h = img.size
    fol = [hex_to_rgba(c) for c in PALETTE["foliage"]]
    layer: list[list[tuple[int, int, int, int] | None]] = [
        [None for _ in range(w)] for _ in range(h)
    ]

    steps = 64
    samples = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        tx = 2.0 * mt * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
        ty = 2.0 * mt * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
        tlen = math.hypot(tx, ty) or 1.0
        tx /= tlen
        ty /= tlen
        nx, ny = -ty, tx
        # Orient normal consistently so d < 0 is top-left sunlit side
        if nx + ny > 0.0:
            nx, ny = -nx, -ny
        samples.append((t, bx, by, tx, ty, nx, ny))

    for y in range(1, h - 1):
        for x in range(1, w - 1):
            best_dist2 = 1e9
            best = None
            for s in samples:
                dx = x - s[1]
                dy = y - s[2]
                d2 = dx * dx + dy * dy
                if d2 < best_dist2:
                    best_dist2 = d2
                    best = s
            if best is None:
                continue
            t, bx, by, tx, ty, nx, ny = best
            dx = x - bx
            dy = y - by
            along = dx * tx + dy * ty
            if (t <= 0.01 and along < -0.35) or (t >= 0.99 and along > 0.35):
                continue

            blade_w = half_w * math.sin(math.pi * (t ** 0.72))
            if t < 0.16:
                blade_w = max(blade_w, 0.65)
            elif t > 0.88:
                blade_w = max(blade_w, 0.35 * (1.0 - t) / 0.12)

            perp = dx * nx + dy * ny
            if abs(perp) <= blade_w and math.sqrt(best_dist2) <= blade_w + 0.45:
                if abs(perp) <= 0.38 and 0.18 < t < 0.82:
                    idx = 3 + light_bias
                elif perp < 0.0:
                    idx = 4 + light_bias
                    if 0.30 < t < 0.68 and light_bias >= 1 and abs(perp) > 0.45:
                        idx += 1
                else:
                    idx = 2 + max(0, light_bias)
                    if light_bias < 0 and perp > 0.65:
                        idx = 1
                idx = max(1, min(6, idx))
                layer[y][x] = fol[idx]

    # Ensure crisp pointed leaf tip
    _, nbx, nby, _, _, _, _ = samples[int(steps * 0.86)]
    nx_i, ny_i = int(round(nbx)), int(round(nby))
    if 1 <= nx_i < w - 1 and 1 <= ny_i < h - 1 and layer[ny_i][nx_i] is None:
        layer[ny_i][nx_i] = fol[max(2, min(5, 4 + light_bias))]

    tip_x, tip_y = int(round(p2[0])), int(round(p2[1]))
    if 0 <= tip_x < w and 0 <= tip_y < h:
        layer[tip_y][tip_x] = fol[0]

    # 1px material-matched outline around interior leaf pixels
    outlined = [row[:] for row in layer]
    for y in range(h):
        for x in range(w):
            if layer[y][x] is not None:
                continue
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                xx, yy = x + ox, y + oy
                if 0 <= xx < w and 0 <= yy < h:
                    val = layer[yy][xx]
                    if val is not None and val != fol[0]:
                        outlined[y][x] = fol[0]
                        break

    px = img.load()
    for y in range(h):
        for x in range(w):
            if outlined[y][x] is not None:
                px[x, y] = outlined[y][x]


def draw_stem(
    img: Image.Image,
    rows: list[tuple[int, int, list[tuple[int, int, int, int]]]],
) -> None:
    px = img.load()
    w, h = img.size
    for y, x_start, cols in rows:
        if 0 <= y < h:
            for i, col in enumerate(cols):
                x = x_start + i
                if 0 <= x < w:
                    px[x, y] = col


def draw_comb(
    img: Image.Image,
    x0: int,
    y0: int,
    pattern: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    px = img.load()
    w, h = img.size
    for dy, row in enumerate(pattern):
        y = y0 + dy
        if not (0 <= y < h):
            continue
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            x = x0 + dx
            if 0 <= x < w:
                px[x, y] = cmap[ch]


def make_cockscomb_sprite() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    f0 = hex_to_rgba(PALETTE["foliage"][0])
    f1 = hex_to_rgba(PALETTE["foliage"][1])
    f2 = hex_to_rgba(PALETTE["foliage"][2])
    f3 = hex_to_rgba(PALETTE["foliage"][3])
    f4 = hex_to_rgba(PALETTE["foliage"][4])
    f5 = hex_to_rgba(PALETTE["foliage"][5])

    m1 = hex_to_rgba(PALETTE["maple"][1])
    m2 = hex_to_rgba(PALETTE["maple"][2])
    m3 = hex_to_rgba(PALETTE["maple"][3])

    comb_map = {
        "0": hex_to_rgba(PALETTE["maple"][0]),  # #2c1024 bottom-right dark burgundy outline
        "1": hex_to_rgba(PALETTE["red"][0]),    # #3a1030 top-left dark crimson outline
        "2": hex_to_rgba(PALETTE["maple"][1]),  # #4c1428 deep velvety crest fold
        "3": hex_to_rgba(PALETTE["maple"][2]),  # #701c2c shaded crimson pleat
        "4": hex_to_rgba(PALETTE["maple"][3]),  # #942c30 rich mid crimson
        "5": hex_to_rgba(PALETTE["red"][3]),    # #b84434 bright crimson ridge
        "6": hex_to_rgba(PALETTE["red"][4]),    # #d86a44 sunlit wavy crest top
        "7": hex_to_rgba(PALETTE["red"][5]),    # #ee9a6a top-left comb peak highlight
    }

    # 1. Grounded contact shadow under the clump
    draw_contact_shadow(img)

    # 2. Back foliage layer (pointed lance leaves behind stems and crests)
    draw_pointed_leaf(img, (12, 15), (7, 10), (2, 8), half_w=1.45, light_bias=0)
    draw_pointed_leaf(img, (17, 15), (18, 9), (19, 4), half_w=1.45, light_bias=1)
    draw_pointed_leaf(img, (23, 15), (27, 13), (29, 12), half_w=1.35, light_bias=-1)
    draw_pointed_leaf(img, (13, 21), (8, 18), (2, 18), half_w=1.75, light_bias=0)
    draw_pointed_leaf(img, (20, 21), (25, 18), (29, 17), half_w=1.75, light_bias=-1)
    draw_pointed_leaf(img, (16, 23), (15, 18), (15, 12), half_w=1.80, light_bias=0)

    # 3. Back upright stems (for Plant A and Plant B)
    stem_a = [
        (11, 11, [f0, m3, m2, f0]),
        (12, 11, [f0, f4, m2, f0]),
        (13, 11, [f0, f4, f2, f0]),
        (14, 11, [f0, f4, f2, f0]),
        (15, 11, [f0, f4, f2, f0]),
        (16, 11, [f0, f4, f2, f0]),
        (17, 11, [f0, f4, f2, f0]),
        (18, 12, [f0, f4, f2, f0]),
        (19, 12, [f0, f3, f2, f0]),
        (20, 12, [f0, f3, f1, f0]),
        (21, 12, [f0, f3, f1, f0]),
        (22, 12, [f0, f3, f1, f0]),
    ]
    draw_stem(img, stem_a)

    stem_b = [
        (13, 24, [f0, m3, m1, f0]),
        (14, 24, [f0, f3, m2, f0]),
        (15, 24, [f0, f3, f2, f0]),
        (16, 24, [f0, f3, f2, f0]),
        (17, 24, [f0, f3, f2, f0]),
        (18, 24, [f0, f3, f1, f0]),
        (19, 23, [f0, f3, f1, f0]),
        (20, 23, [f0, f3, f1, f0]),
        (21, 23, [f0, f2, f1, f0]),
        (22, 22, [f0, f2, f1, f0]),
        (23, 22, [f0, f2, f1, f0]),
        (24, 22, [f0, f2, f1, f0]),
    ]
    draw_stem(img, stem_b)

    # Pointed upper stem leaves sprouting beneath back crests
    draw_pointed_leaf(img, (11, 12), (8, 11), (5, 10), half_w=1.05, light_bias=1)
    draw_pointed_leaf(img, (14, 12), (16, 11), (18, 10), half_w=1.05, light_bias=0)
    draw_pointed_leaf(img, (24, 14), (22, 13), (20, 12), half_w=1.00, light_bias=0)
    draw_pointed_leaf(img, (27, 15), (28, 14), (29, 15), half_w=1.00, light_bias=-1)

    # 4. Back wavy rooster-comb crests (Comb A upper-left, Comb B upper-right)
    comb_a = [
        "..11.11....",
        ".176165011.",
        "16526526650",
        "17656455340",
        "05453543430",
        ".045344230.",
        "..0434320..",
        "...03420...",
        "....0320...",
        "....0320...",
    ]
    draw_comb(img, 7, 1, comb_a, comb_map)

    comb_b = [
        "....11.11..",
        ".111651650.",
        "17525425440",
        "16654553430",
        "04354343230",
        ".044343220.",
        "..0343220..",
        "...034220..",
        "....0320...",
        "....0320...",
    ]
    draw_comb(img, 20, 3, comb_b, comb_map)

    # 5. Mid-clump green leaves sprouting from back/mid stems
    draw_pointed_leaf(img, (12, 19), (11, 15), (11, 12), half_w=1.20, light_bias=1)
    draw_pointed_leaf(img, (10, 24), (5, 22), (2, 23), half_w=1.70, light_bias=1)
    draw_pointed_leaf(img, (25, 19), (28, 19), (29, 21), half_w=1.40, light_bias=-1)
    draw_pointed_leaf(img, (22, 24), (26, 23), (29, 25), half_w=1.65, light_bias=-1)

    # 6. Front upright stems (for Plant C front-left and Plant D front-center-right)
    stem_c = [
        (20, 4, [f0, m3, m2, f0]),
        (21, 4, [f0, f5, f3, f0]),
        (22, 4, [f0, f5, f3, f0]),
        (23, 5, [f0, f5, f3, f0]),
        (24, 5, [f0, f4, f3, f0]),
        (25, 6, [f0, f4, f2, f0]),
        (26, 6, [f0, f4, f2, f0]),
    ]
    draw_stem(img, stem_c)

    stem_d = [
        (22, 17, [f0, m3, m2, f0]),
        (23, 17, [f0, f4, f2, f0]),
        (24, 17, [f0, f4, f2, f0]),
        (25, 17, [f0, f4, f2, f0]),
        (26, 16, [f0, f4, f2, f0]),
        (27, 16, [f0, f3, f2, f0]),
    ]
    draw_stem(img, stem_d)

    # Pointed green leaves spreading beneath front stems while leaving stem necks visible
    draw_pointed_leaf(img, (5, 23), (3, 21), (2, 20), half_w=1.15, light_bias=1)
    draw_pointed_leaf(img, (8, 23), (10, 22), (12, 21), half_w=1.25, light_bias=1)
    draw_pointed_leaf(img, (17, 24), (14, 23), (11, 24), half_w=1.35, light_bias=1)
    draw_pointed_leaf(img, (20, 24), (23, 22), (26, 22), half_w=1.35, light_bias=0)

    # 7. Front wavy rooster-comb crests (Comb C front-left, Comb D front-center-right)
    comb_c = [
        "..11.11...",
        ".17617501.",
        "1762652650",
        "1656545430",
        "0545343230",
        ".04434220.",
        "..034320..",
        "...0320...",
        "...0320...",
    ]
    draw_comb(img, 1, 11, comb_c, comb_map)

    comb_d = [
        "...11.11...",
        ".117616500.",
        "17652552650",
        "16565365440",
        "05354254230",
        ".045344320.",
        "..0434320..",
        "...03420...",
        "....0320...",
        "....0320...",
    ]
    draw_comb(img, 13, 12, comb_d, comb_map)

    # 8. Foreground base rosette leaves overlapping root crown in 3/4 view
    draw_pointed_leaf(img, (8, 26), (6, 27), (4, 28), half_w=1.25, light_bias=1)
    draw_pointed_leaf(img, (14, 26), (13, 28), (12, 29), half_w=1.35, light_bias=1)
    draw_pointed_leaf(img, (19, 27), (22, 28), (25, 28), half_w=1.25, light_bias=0)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    valid_rgbs = build_valid_rgb_set()
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = make_cockscomb_sprite()
    validate_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-garden-cockscomb.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()