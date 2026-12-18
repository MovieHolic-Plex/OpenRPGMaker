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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {rgb for cols in RAMPS.values() for rgb in cols}


def set_px(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (*rgb, 255))


def draw_pomegranate_halves() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    cedar = RAMPS["cedar"]
    wood = RAMPS["wood"]
    red = RAMPS["red"]
    maple = RAMPS["maple"]
    pink = RAMPS["pink"]

    # 1. Soft opaque contact shadow under the bottom-right of the low oval board
    shadow_col = wood[0]
    for x in range(14, 26):
        set_px(img, x, 15, shadow_col)
    for x in range(26, 29):
        set_px(img, x, 14, shadow_col)
    set_px(img, 29, 13, shadow_col)
    set_px(img, 30, 12, shadow_col)

    # 2. Low oval wooden cutting/display board in 3/4 top-down perspective (x=1..30, y=5..15)
    for y in range(8, 12):
        set_px(img, 1, y, cedar[0])
        set_px(img, 30, y, cedar[0])

    # x = 2 and x = 29
    set_px(img, 2, 8, cedar[0])
    set_px(img, 2, 9, cedar[6])
    set_px(img, 2, 10, cedar[3])
    set_px(img, 2, 11, cedar[2])
    set_px(img, 2, 12, cedar[0])

    set_px(img, 29, 8, cedar[0])
    set_px(img, 29, 9, cedar[2])
    set_px(img, 29, 10, cedar[1])
    set_px(img, 29, 11, cedar[1])
    set_px(img, 29, 12, cedar[0])

    # x = 3..5
    for x in range(3, 6):
        set_px(img, x, 7, cedar[0])
        set_px(img, x, 8, cedar[6] if x < 5 else cedar[5])
        set_px(img, x, 9, cedar[5])
        set_px(img, x, 10, cedar[6] if x < 5 else cedar[5])
        set_px(img, x, 11, cedar[3])
        set_px(img, x, 12, cedar[2])
        set_px(img, x, 13, cedar[0])

    # x = 6..9
    for x in range(6, 10):
        set_px(img, x, 6, cedar[0])
        for y in range(7, 11):
            set_px(img, x, y, cedar[5] if x < 8 else cedar[4])
        set_px(img, x, 11, cedar[5])
        set_px(img, x, 12, cedar[3])
        set_px(img, x, 13, cedar[2])
        set_px(img, x, 14, cedar[0])

    # x = 10..21
    for x in range(10, 22):
        set_px(img, x, 5, cedar[0])
        for y in range(6, 12):
            base = cedar[4] if x < 18 else cedar[3]
            set_px(img, x, y, base)
        bevel = cedar[5] if x < 15 else (cedar[4] if x < 19 else cedar[3])
        set_px(img, x, 12, bevel)
        w1 = cedar[3] if x < 12 else (cedar[2] if x < 20 else cedar[1])
        w2 = cedar[2] if x < 13 else cedar[1]
        set_px(img, x, 13, w1)
        set_px(img, x, 14, w2)
        set_px(img, x, 15, cedar[0] if x < 14 else wood[0])

    # x = 22..25
    for x in range(22, 26):
        set_px(img, x, 6, cedar[0])
        for y in range(7, 11):
            set_px(img, x, y, cedar[3])
        set_px(img, x, 11, cedar[3] if x < 24 else cedar[2])
        set_px(img, x, 12, cedar[2] if x == 22 else cedar[1])
        set_px(img, x, 13, cedar[1])
        set_px(img, x, 14, cedar[0])

    # x = 26..28
    for x in range(26, 29):
        set_px(img, x, 7, cedar[0])
        set_px(img, x, 8, cedar[3] if x == 26 else cedar[2])
        set_px(img, x, 9, cedar[2])
        set_px(img, x, 10, cedar[2])
        set_px(img, x, 11, cedar[1])
        set_px(img, x, 12, cedar[1])
        set_px(img, x, 13, cedar[0])

    # Subtle wood grain streaks on top plane
    for x in (13, 14, 15):
        set_px(img, x, 7, cedar[3])
    for x in (12, 13, 14):
        set_px(img, x, 12, cedar[4])

    # Cast shadows of the whole pomegranate and the cut half on the board top surface
    for x, y, col in [
        (14, 8, cedar[2]),
        (13, 9, cedar[1]), (14, 9, cedar[2]),
        (12, 10, cedar[1]), (13, 10, cedar[1]), (14, 10, cedar[2]),
        (11, 11, cedar[1]), (12, 11, cedar[1]), (13, 11, cedar[2]), (14, 11, cedar[2]),
        (17, 11, cedar[2]),
        (27, 9, cedar[1]), (28, 9, cedar[2]),
        (26, 10, cedar[1]), (27, 10, cedar[1]), (28, 10, cedar[2]),
        (25, 11, cedar[1]), (26, 11, cedar[1]),
        (20, 12, cedar[3]), (21, 12, cedar[2]),
    ]:
        set_px(img, x, y, col)

    # 3. Whole round scarlet pomegranate with its flared crown (left side: x=3..13, y=0..11)
    # Crown (calyx): 3 pointed prongs at y=0, flared cup at y=1, pinched base at y=2
    for x in (6, 8, 10):
        set_px(img, x, 0, red[0])

    crown_y1 = [
        (5, red[0]),
        (6, red[4]),
        (7, maple[0]),
        (8, red[3]),
        (9, maple[0]),
        (10, red[2]),
        (11, red[0]),
    ]
    for x, col in crown_y1:
        set_px(img, x, 1, col)

    crown_y2 = [
        (6, red[0]),
        (7, red[3]),
        (8, red[2]),
        (9, red[1]),
        (10, red[0]),
    ]
    for x, col in crown_y2:
        set_px(img, x, 2, col)

    # Plump round pomegranate body (y=3..11, x=3..13)
    whole_rows = {
        3: (4, [red[0], red[0], red[4], red[3], red[2], red[2], red[1], red[0], red[0]]),
        4: (3, [red[0], red[4], red[5], red[5], red[4], red[3], red[3], red[2], red[2], red[1], red[0]]),
        5: (3, [red[0], red[4], red[5], red[4], red[4], red[3], red[3], red[2], red[1], red[1], red[0]]),
        6: (3, [red[0], red[3], red[4], red[4], red[3], red[3], red[2], red[2], red[1], maple[1], red[0]]),
        7: (3, [red[0], red[3], red[3], red[3], red[3], red[2], red[2], red[1], red[1], maple[1], red[0]]),
        8: (3, [red[0], red[2], red[3], red[2], red[2], red[2], red[1], red[1], maple[1], maple[1], red[0]]),
        9: (4, [red[0], red[2], red[2], red[2], red[1], red[1], maple[1], maple[1], red[0]]),
        10: (5, [red[0], red[1], red[1], maple[1], maple[1], maple[1], red[0]]),
        11: (6, [red[0], red[0], red[0], red[0], red[0]]),
    }
    for y, (start_x, cols) in whole_rows.items():
        for dx, col in enumerate(cols):
            set_px(img, start_x + dx, y, col)

    # 4. Single cut pomegranate half lying cut-side-up (right side: x=15..27, y=3..11)
    # Filled edge-to-edge on its cut top face with a dense staggered mass of tiny ruby/red seeds
    # and NO white lines or face-like partitions, above a rounded scarlet outer bowl front face.
    c = maple[1]  # narrow deep ruby crevice between tiny arils
    d = maple[2]  # dark ruby seed facet
    r = maple[3]  # rich ruby seed body
    R = red[3]    # bright scarlet-crimson seed body
    H = red[4]    # warm bright red seed crown
    p = pink[2]   # translucent berry-ruby seed
    P = pink[3]   # glossy ruby-pink seed highlight
    G = pink[4]   # tiny wet pinpoint glint on top-left seeds

    half_rows = {
        3: (18, [red[0]] * 7),
        4: (16, [red[0], red[0], R, d, G, r, P, d, r, red[0], red[0]]),
        5: (15, [red[0], R, P, d, H, c, P, d, R, c, p, d, red[0]]),
        6: (15, [red[0], d, r, G, d, R, c, H, d, P, c, r, red[0]]),
        7: (15, [red[0], red[4], P, c, R, d, P, c, r, d, p, red[2], red[0]]),
        8: (15, [red[0], red[4], red[5], red[5], red[4], red[4], red[4], red[3], red[3], red[2], red[2], red[1], red[0]]),
        9: (16, [red[0], red[3], red[3], red[3], red[2], red[2], red[2], red[1], red[1], red[1], red[0]]),
        10: (17, [red[0], red[2], red[2], red[1], red[1], red[1], maple[1], maple[1], red[0]]),
        11: (18, [red[0]] * 7),
    }
    for y, (start_x, cols) in half_rows.items():
        for dx, col in enumerate(cols):
            set_px(img, start_x + dx, y, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_pomegranate_halves()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-market-pomegranate-halves.png"))


if __name__ == "__main__":
    main()