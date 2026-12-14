import os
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


def allowed_rgb_set() -> set[tuple[int, int, int]]:
    s = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            s.add((rgba[0], rgba[1], rgba[2]))
    return s


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    valid_rgbs = allowed_rgb_set()
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_melon(
    px,
    x0: int,
    y0: int,
    melon_mask: set[tuple[int, int]],
    is_front: bool,
) -> set[tuple[int, int]]:
    """Draw a 25x10 smooth pale-yellow oval melon with thin white lengthwise stripes."""
    y_out = hex_to_rgba(PALETTE["yellow"][0])
    y_seam = hex_to_rgba(PALETTE["yellow"][1])
    y_shd2 = hex_to_rgba(PALETTE["yellow"][2])
    y_shd1 = hex_to_rgba(PALETTE["yellow"][3])
    y_base = hex_to_rgba(PALETTE["yellow"][4])
    y_high = hex_to_rgba(PALETTE["yellow"][5])

    w_bright = hex_to_rgba(PALETTE["white"][6])
    w_mid = hex_to_rgba(PALETTE["white"][5])
    w_shd = hex_to_rgba(PALETTE["white"][4])

    # Tapered 25x10 oval horizontal spans per local row v (0..9)
    row_spans = [
        (7, 17),  # v=0
        (4, 20),  # v=1
        (2, 22),  # v=2
        (1, 23),  # v=3
        (0, 24),  # v=4
        (0, 24),  # v=5
        (1, 23),  # v=6
        (2, 22),  # v=7
        (4, 20),  # v=8
        (7, 17),  # v=9
    ]

    local_set = set()
    for v, (u_min, u_max) in enumerate(row_spans):
        for u in range(u_min, u_max + 1):
            local_set.add((u, v))

    # Ambient occlusion tuck on back melon right before front melon overlaps it
    if is_front:
        for (u, v) in local_set:
            gx, gy = x0 + u, y0 + v - 1
            if (gx, gy) in melon_mask and (u, v - 1) not in local_set:
                cur = px[gx, gy]
                if cur in (w_bright, w_mid):
                    px[gx, gy] = w_shd
                elif cur in (y_high, y_base):
                    px[gx, gy] = y_shd1

    # Upper lengthwise white stripe (arches over 3/4 top plane, converges to poles)
    stripe_top = set()
    for u in range(7, 18):
        stripe_top.add((u, 2))
    for u in (4, 5, 6, 18, 19, 20):
        stripe_top.add((u, 3))
    for u in (3, 21):
        stripe_top.add((u, 4))

    # Lower lengthwise white stripe (curves gently across 3/4 front face)
    stripe_front = set()
    for u in range(7, 18):
        stripe_front.add((u, 6))
    for u in (4, 5, 6, 18, 19, 20):
        stripe_front.add((u, 5))

    drawn = set()
    for v, (u_min, u_max) in enumerate(row_spans):
        for u in range(u_min, u_max + 1):
            gx, gy = x0 + u, y0 + v
            is_border = (
                (u - 1, v) not in local_set
                or (u + 1, v) not in local_set
                or (u, v - 1) not in local_set
                or (u, v + 1) not in local_set
            )

            if is_border:
                # Internal overlap seam between front and back melon stays soft, no dark band
                if is_front and (gx, gy) in melon_mask and v <= 3 and u <= 15:
                    px[gx, gy] = y_seam
                else:
                    px[gx, gy] = y_out
            else:
                if (u, v) in stripe_top:
                    if u <= 14:
                        px[gx, gy] = w_bright
                    elif u <= 18:
                        px[gx, gy] = w_mid
                    else:
                        px[gx, gy] = w_shd
                elif (u, v) in stripe_front:
                    if u <= 12:
                        px[gx, gy] = w_bright
                    elif u <= 17:
                        px[gx, gy] = w_mid
                    else:
                        px[gx, gy] = w_shd
                else:
                    # Smooth 3/4 top-left lit pale yellow volume
                    if v == 1:
                        px[gx, gy] = y_high if u <= 14 else y_base
                    elif v == 2:
                        px[gx, gy] = y_high if u <= 15 else (y_base if u <= 19 else y_shd1)
                    elif v == 3:
                        if u <= 13:
                            px[gx, gy] = y_high
                        elif u <= 18:
                            px[gx, gy] = y_base
                        else:
                            px[gx, gy] = y_shd1
                    elif v == 4:
                        if u == 1 or u == 23:
                            px[gx, gy] = y_shd1
                        elif u <= 12:
                            px[gx, gy] = y_high
                        elif u <= 18:
                            px[gx, gy] = y_base
                        else:
                            px[gx, gy] = y_shd1
                    elif v == 5:
                        if u == 1:
                            px[gx, gy] = y_shd1
                        elif u == 23:
                            px[gx, gy] = y_shd2
                        elif u <= 15:
                            px[gx, gy] = y_base
                        elif u <= 20:
                            px[gx, gy] = y_shd1
                        else:
                            px[gx, gy] = y_shd2
                    elif v == 6:
                        if u <= 6:
                            px[gx, gy] = y_base
                        elif u <= 18:
                            px[gx, gy] = y_shd1
                        else:
                            px[gx, gy] = y_shd2
                    elif v == 7:
                        if u <= 11:
                            px[gx, gy] = y_shd1
                        else:
                            px[gx, gy] = y_shd2
                    else:  # v == 8
                        px[gx, gy] = y_shd1 if u <= 9 else y_shd2

            drawn.add((gx, gy))
    return drawn


def make_ribbon_melon_bundle() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    sh_dark = hex_to_rgba(PALETTE["pavement"][0])
    sh_soft = hex_to_rgba(PALETTE["pavement"][1])

    # Soft opaque contact shadow under both side-by-side melons
    for x in range(3, 6):
        px[x, 9] = sh_soft
    for x in range(4, 7):
        px[x, 10] = sh_dark if x == 5 else sh_soft

    for x in range(10, 27):
        px[x, 14] = sh_dark if 12 <= x <= 24 else sh_soft
    for x in range(11, 26):
        px[x, 15] = sh_dark if 13 <= x <= 23 else sh_soft

    # Two smooth pale-yellow oval melons lying parallel side-by-side in 3/4 view
    melon_pixels = set()
    melon_pixels |= draw_melon(px, x0=1, y0=1, melon_mask=melon_pixels, is_front=False)
    melon_pixels |= draw_melon(px, x0=6, y0=5, melon_mask=melon_pixels, is_front=True)

    # Thin green ribbon tied around the pair with a small crisp bow between them
    g0 = hex_to_rgba(PALETTE["green"][0])
    g1 = hex_to_rgba(PALETTE["green"][1])
    g2 = hex_to_rgba(PALETTE["green"][2])
    g3 = hex_to_rgba(PALETTE["green"][3])
    g4 = hex_to_rgba(PALETTE["green"][4])
    g5 = hex_to_rgba(PALETTE["green"][5])
    y_base = hex_to_rgba(PALETTE["yellow"][4])
    y_seam = hex_to_rgba(PALETTE["yellow"][1])

    # Strap over back melon
    px[14, 1] = g0
    px[15, 1] = g0
    px[14, 2] = g4
    px[15, 2] = g3

    # Crisp thin-ribbon butterfly bow nestled in the top crease between both melons (y=3..5)
    # Row y=3: upper wing tips + incoming 2px strap; clear pinch gaps cleanly
    px[12, 3] = g4
    px[13, 3] = g5
    px[14, 3] = y_base
    px[15, 3] = g4
    px[16, 3] = g2
    px[17, 3] = y_base
    px[18, 3] = g4
    px[19, 3] = g3

    # Row y=4: pinched bow waist & center knot
    px[12, 4] = g3
    px[13, 4] = g4
    px[14, 4] = g2
    px[15, 4] = g5
    px[16, 4] = g4
    px[17, 4] = g2
    px[18, 4] = g3
    px[19, 4] = g1

    # Row y=5: lower wing tips + outgoing 2px strap crossing seam
    px[12, 5] = g2
    px[13, 5] = g0
    px[14, 5] = y_seam
    px[15, 5] = g3
    px[16, 5] = g2
    px[17, 5] = y_seam
    px[18, 5] = g0
    px[19, 5] = g1

    # Thin 2px green ribbon wrapping over the rounded 3/4 belly of the front melon
    px[16, 6] = g5
    px[17, 6] = g3

    px[16, 7] = g4
    px[17, 7] = g3

    px[17, 8] = g4
    px[18, 8] = g2

    px[17, 9] = g4
    px[18, 9] = g2

    px[17, 10] = g3
    px[18, 10] = g2

    px[17, 11] = g3
    px[18, 11] = g1

    px[16, 12] = g2
    px[17, 12] = g1

    px[16, 13] = g2
    px[17, 13] = g1

    px[16, 14] = g0
    px[17, 14] = g0

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = make_ribbon_melon_bundle()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-market-ribbon-melon-bundle.png"))


if __name__ == "__main__":
    main()