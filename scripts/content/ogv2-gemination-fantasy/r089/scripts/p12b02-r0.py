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


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def put_row(px, y: int, x_start: int, colors: list[tuple[int, int, int, int]]) -> None:
    for i, col in enumerate(colors):
        px[x_start + i, y] = col


def draw_hamper_sprite() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow under the hamper (shifted slightly bottom-right)
    for x in range(6, 28):
        px[x, 29] = c("asphalt", 0)
    px[5, 29] = c("asphalt", 1)
    px[28, 29] = c("asphalt", 1)
    for x in range(7, 27):
        px[x, 30] = c("asphalt", 1)
    px[28, 27] = c("asphalt", 1)
    px[28, 28] = c("asphalt", 0)
    px[29, 28] = c("asphalt", 1)

    # 2. Closed wicker hamper front body (x = 4..27, y = 17..28)
    for y in range(17, 29):
        px[4, y] = c("cha", 0)
        px[27, y] = c("cha", 0)
    for x in range(4, 28):
        px[x, 28] = c("cha", 0)

    # Cast shadow directly beneath overhanging lid rim (y = 17)
    for x in range(5, 27):
        px[x, 17] = c("cha", 2) if x < 9 else c("cha", 1)

    # Wrapped vertical corner posts (x = 5..6 lit left, x = 25..26 shaded right)
    for y in range(18, 27):
        even = (y % 2 == 0)
        if y < 24:
            px[5, y] = c("cha", 6 if even else 5)
            px[6, y] = c("cha", 5 if even else 4)
        else:
            px[5, y] = c("cha", 5 if even else 4)
            px[6, y] = c("cha", 4 if even else 3)
        px[25, y] = c("cha", 3 if even else 2)
        px[26, y] = c("cha", 2 if even else 1)

    # Staggered horizontal/vertical rattan basketweave field (x = 7..24, y = 18..26)
    for y in range(18, 27):
        shift = 0 if (y % 2 == 0) else 2
        low_shade = 1 if y >= 24 else 0
        for x in range(7, 25):
            phase = (x - 7 + shift) % 4
            if x <= 13:
                # Top-left lit zone
                tones = [6 - low_shade, 5 - low_shade, 4 - low_shade, 2]
            elif x <= 19:
                # Mid-lit center zone
                tones = [5 - low_shade, 4 - low_shade, 3, 2 if low_shade == 0 else 1]
            else:
                # Shaded right zone
                tones = [4 - low_shade, 3 - low_shade, 2, 1]
            px[x, y] = c("cha", tones[phase])

    # Braided bottom base trim (y = 27)
    for x in range(5, 27):
        even = (x % 2 == 0)
        if x <= 12:
            px[x, 27] = c("cha", 5 if even else 4)
        elif x <= 20:
            px[x, 27] = c("cha", 4 if even else 3)
        else:
            px[x, 27] = c("cha", 3 if even else 2)

    # 3. Closed wicker lid (x = 3..28, top plane y = 4..13, overhanging rim y = 14..16)
    for x in range(4, 28):
        px[x, 4] = c("cha", 0)
    for y in range(5, 17):
        px[3, y] = c("cha", 0)
        px[28, y] = c("cha", 0)

    # Lid top surface woven fill and braided border frame (y = 5..13, x = 4..27)
    for y in range(5, 14):
        for x in range(4, 28):
            if y == 5:
                px[x, y] = c("cha", 6 if x <= 16 else 5)
            elif x == 4:
                px[x, y] = c("cha", 6 if y <= 11 else 5)
            elif x == 27:
                px[x, y] = c("cha", 4 if y <= 8 else 3)
            else:
                weave = ((x + y) % 2 == 0)
                if x <= 11:
                    px[x, y] = c("cha", 6 if weave else 5)
                elif x <= 20:
                    px[x, y] = c("cha", 5 if weave else 4)
                else:
                    px[x, y] = c("cha", 4 if weave else 3)

    # Braided overhanging front lid rim (y = 14..16)
    for x in range(4, 28):
        notch_top = ((x % 3) != 0)
        if x <= 11:
            px[x, 14] = c("cha", 7 if (x in (4, 5, 7, 8)) else (6 if notch_top else 5))
        elif x <= 20:
            px[x, 14] = c("cha", 6 if notch_top else 5)
        else:
            px[x, 14] = c("cha", 5 if notch_top else 4)

        notch_bot = (((x + 1) % 3) != 0)
        if x <= 11:
            px[x, 15] = c("cha", 5 if notch_bot else 4)
        elif x <= 20:
            px[x, 15] = c("cha", 4 if notch_bot else 3)
        else:
            px[x, 15] = c("cha", 3 if notch_bot else 2)

        px[x, 16] = c("cha", 0)

    # Central leather/darkwood strap & brass stud clasp locking the closed lid (x = 14..17, y = 15..19)
    put_row(px, 15, 14, [c("darkwood", 0), c("darkwood", 4), c("darkwood", 3), c("darkwood", 0)])
    put_row(px, 16, 14, [c("darkwood", 0), c("darkwood", 4), c("darkwood", 3), c("darkwood", 0)])
    put_row(px, 17, 14, [c("darkwood", 0), c("yellow", 4), c("yellow", 2), c("darkwood", 0)])
    put_row(px, 18, 14, [c("darkwood", 0), c("darkwood", 3), c("darkwood", 2), c("darkwood", 0)])
    put_row(px, 19, 15, [c("darkwood", 0), c("darkwood", 0), c("cha", 1)])
    px[18, 18] = c("cha", 1)

    # 4. Cast shadow of the folded shirt onto the wicker lid top surface
    for y in range(6, 13):
        px[25, y] = c("cha", 2 if y >= 7 else 3)
    px[7, 12] = c("cha", 3)
    px[24, 12] = c("cha", 2)
    px[8, 13] = c("cha", 3)
    for x in range(9, 25):
        px[x, 13] = c("cha", 2)
    px[25, 13] = c("cha", 3)

    # 5. White ruffled pirate shirt folded neatly on top of the closed lid (x = 7..24, y = 2..12)
    W = lambda idx: c("white", idx)
    CR = lambda idx: c("cream", idx)

    # Raised flared V-collar outlines & shoulders (y = 2..4)
    put_row(px, 2, 12, [W(0), W(0), W(0)])
    put_row(px, 2, 17, [W(0), W(0), W(0)])

    put_row(
        px,
        3,
        8,
        [
            W(0), W(0), W(0),          # left shoulder top outline (8..10)
            W(0),                      # left collar outer edge (11)
            W(6), W(6), W(5),          # lit left collar flap (12..14)
            W(0), W(0),                # back neck rim (15..16)
            W(4), W(5), W(5),          # lit right collar flap (17..19)
            W(0),                      # right collar outer edge (20)
            W(0), W(0), W(0),          # right shoulder top outline (21..23)
        ],
    )

    put_row(
        px,
        4,
        7,
        [
            W(0),                      # shirt left outline (7)
            W(6), W(6), W(6),          # lit left shoulder fold (8..10)
            W(2),                      # left collar crease (11)
            W(6), W(5), W(3),          # left collar wing (12..14)
            W(1), W(2),                # open V-neck interior shadow (15..16)
            W(3), W(5), W(4),          # right collar wing (17..19)
            W(2),                      # right collar crease (20)
            W(5), W(5), W(4),          # right shoulder fold (21..23)
            W(0),                      # shirt right outline (24)
        ],
    )

    # Collar points & cream pirate neck lacing (y = 5)
    put_row(
        px,
        5,
        7,
        [
            W(0),
            W(6), W(5), W(5), W(3),    # left folded body (8..11)
            W(2), W(6), W(1),          # under-collar shadow, tip, V-neck edge (12..14)
            CR(4), CR(2),              # cream drawstring knot at throat (15..16)
            W(1), W(5), W(2),          # V-neck edge, tip, under-collar shadow (17..19)
            W(3), W(4), W(4), W(3),    # right folded body (20..23)
            W(0),
        ],
    )

    # Folded chest panels + 3 cascading tiers of pleated jabot ruffles (y = 6..10)
    put_row(
        px,
        6,
        7,
        [
            W(0),
            W(6), W(5), W(5), W(3),
            W(5), W(6), W(3), W(6), W(3), W(6), W(5), W(3),  # ruffle tier 1 top
            W(2), W(4), W(4), W(3),
            W(0),
        ],
    )
    put_row(
        px,
        7,
        7,
        [
            W(0),
            W(6), W(5), W(5), W(2),
            W(2), W(6), W(2), W(6), W(2), W(5), W(2), W(4),  # ruffle tier 1 scalloped shadow
            W(2), W(4), W(4), W(3),
            W(0),
        ],
    )
    put_row(
        px,
        8,
        7,
        [
            W(0),
            W(5), W(3), W(3), W(2),                          # neat left folded sleeve crease
            W(6), W(3), W(6), W(3), W(6), W(3), W(5), W(2),  # ruffle tier 2 staggered peaks
            W(1), W(2), W(2), W(2),                          # neat right folded sleeve crease
            W(0),
        ],
    )
    put_row(
        px,
        9,
        7,
        [
            W(0),
            W(6), W(5), W(5), W(3),
            W(5), W(1), W(6), W(1), W(5), W(2), W(5), W(1),  # ruffle tier 2 deep scalloped hem
            W(2), W(4), W(4), W(3),
            W(0),
        ],
    )
    put_row(
        px,
        10,
        7,
        [
            W(0),
            W(5), W(5), W(4), W(2),
            W(6), W(4), W(6), W(3), W(6), W(3), W(5), W(2),  # ruffle tier 3 puffy bottom frills
            W(2), W(4), W(3), W(2),
            W(0),
        ],
    )

    # Front thickness of folded fabric bundle (y = 11) and bottom outline (y = 12)
    put_row(
        px,
        11,
        7,
        [
            W(0),
            W(3), W(3), W(3), W(2),
            W(2), W(1), W(2), W(1), W(2), W(1), W(2), W(1),
            W(2), W(2), W(2), W(1),
            W(0),
        ],
    )
    for x in range(8, 24):
        px[x, 12] = W(0)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    allowed_rgb = set()
    for shades in PALETTE.values():
        for hex_str in shades:
            r, g, b, _ = hex_to_rgba(hex_str)
            allowed_rgb.add((r, g, b))

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Palette violation #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-pirate-ruffled-shirt-hamper"
    img = draw_hamper_sprite()
    validate_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()