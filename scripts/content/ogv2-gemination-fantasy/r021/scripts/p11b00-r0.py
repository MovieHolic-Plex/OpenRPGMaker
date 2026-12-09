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


ALLOWED_RGB = {
    (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
    for ramp in PALETTE.values()
    for h in ramp
}


def put_px(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def fill_span(img: Image.Image, x0: int, x1: int, y: int, hex_color: str) -> None:
    rgba = hex_to_rgba(hex_color)
    for x in range(x0, x1 + 1):
        if 0 <= x < img.width and 0 <= y < img.height:
            img.putpixel((x, y), rgba)


def draw_large_bowl(img: Image.Image, cx: int, cy: int, ramp: list[str], glint: str) -> None:
    """Draw a 7x7 round lawn bowl (3-5-7-7-7-5-3 silhouette) with top-left highlight."""
    rows = {
        -3: [(-1, ramp[0]), (0, ramp[0]), (1, ramp[0])],
        -2: [(-2, ramp[0]), (-1, ramp[5]), (0, ramp[4]), (1, ramp[3]), (2, ramp[0])],
        -1: [
            (-3, ramp[0]),
            (-2, ramp[5]),
            (-1, glint),
            (0, ramp[5]),
            (1, ramp[3]),
            (2, ramp[2]),
            (3, ramp[0]),
        ],
        0: [
            (-3, ramp[0]),
            (-2, ramp[4]),
            (-1, ramp[4]),
            (0, ramp[3]),
            (1, ramp[2]),
            (2, ramp[1]),
            (3, ramp[0]),
        ],
        1: [
            (-3, ramp[0]),
            (-2, ramp[3]),
            (-1, ramp[3]),
            (0, ramp[2]),
            (1, ramp[2]),
            (2, ramp[1]),
            (3, ramp[0]),
        ],
        2: [(-2, ramp[0]), (-1, ramp[2]), (0, ramp[1]), (1, ramp[1]), (2, ramp[0])],
        3: [(-1, ramp[0]), (0, ramp[0]), (1, ramp[0])],
    }
    for dy, pixels in rows.items():
        for dx, color in pixels:
            put_px(img, cx + dx, cy + dy, color)


def draw_fa_court_vommels() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    wood = PALETTE["wood"]
    foliage = PALETTE["foliage"]
    white = PALETTE["white"]

    # 1. Grass patch beside and underneath the rack + soft contact shadows
    put_px(img, 27, 10, foliage[0])
    put_px(img, 27, 11, foliage[5])
    put_px(img, 27, 12, foliage[6])
    put_px(img, 28, 12, foliage[4])
    put_px(img, 31, 12, foliage[0])

    # Row y=13: under-rack contact shadow & grass patch under jack ball
    put_px(img, 0, 13, foliage[0])
    put_px(img, 3, 13, foliage[2])
    fill_span(img, 4, 23, 13, foliage[1])
    for x in (4, 22, 23):
        put_px(img, x, 13, foliage[0])
    for x in (7, 12, 17):
        put_px(img, x, 13, foliage[2])

    put_px(img, 26, 13, foliage[3])
    put_px(img, 27, 13, foliage[5])
    put_px(img, 28, 13, foliage[3])
    put_px(img, 29, 13, foliage[1])  # Contact shadow directly beneath jack ball
    put_px(img, 30, 13, foliage[1])
    put_px(img, 31, 13, foliage[0])

    # Row y=14 & y=15: dark foliage[0] bottom outline and front turf edge
    fill_span(img, 1, 25, 14, foliage[0])
    put_px(img, 26, 14, foliage[3])
    put_px(img, 27, 14, foliage[4])
    put_px(img, 28, 14, foliage[3])
    put_px(img, 29, 14, foliage[2])
    put_px(img, 30, 14, foliage[0])
    fill_span(img, 26, 29, 15, foliage[0])

    # 2. Wooden rack in 3/4 top-down view (x=0..26, y=6..13)
    # Visible 3/4 top plane (y=6..8, ~38% of rack height)
    put_px(img, 0, 6, wood[0])
    fill_span(img, 1, 24, 6, wood[6])
    put_px(img, 25, 6, wood[5])
    put_px(img, 26, 6, wood[0])

    put_px(img, 0, 7, wood[0])
    fill_span(img, 1, 24, 7, wood[5])
    for peak_x in (1, 7, 13, 19):
        put_px(img, peak_x, 7, wood[6])
    put_px(img, 25, 7, wood[4])
    put_px(img, 26, 7, wood[0])

    # Front lip of 3/4 top plane (y=8) with sculpted cradle dips and lit divider ridges
    row_y8 = [
        wood[0],
        wood[6], wood[6],
        wood[5], wood[4], wood[5],
        wood[6], wood[6], wood[5],
        wood[5], wood[4], wood[5],
        wood[6], wood[6], wood[5],
        wood[5], wood[4], wood[5],
        wood[5], wood[6], wood[5],
        wood[4], wood[4], wood[4],
        wood[5], wood[4],
        wood[0],
    ]
    for x, c in enumerate(row_y8):
        put_px(img, x, 8, c)

    # Front vertical face (y=9..11) showing depth, divider ribs, oak grain, and bottom-right shade
    row_y9 = [
        wood[0],
        wood[4], wood[3],
        wood[2], wood[2], wood[2],
        wood[3], wood[4], wood[3],
        wood[2], wood[2], wood[2],
        wood[3], wood[4], wood[3],
        wood[2], wood[2], wood[2],
        wood[3], wood[4], wood[3],
        wood[2], wood[1], wood[2],
        wood[3], wood[2],
        wood[0],
    ]
    for x, c in enumerate(row_y9):
        put_px(img, x, 9, c)

    row_y10 = [
        wood[0],
        wood[4], wood[3],
        wood[3], wood[4], wood[4],
        wood[3], wood[3], wood[2],
        wood[3], wood[4], wood[4],
        wood[3], wood[3], wood[2],
        wood[3], wood[4], wood[3],
        wood[3], wood[3], wood[2],
        wood[3], wood[2], wood[2],
        wood[3], wood[2],
        wood[0],
    ]
    for x, c in enumerate(row_y10):
        put_px(img, x, 10, c)

    row_y11 = [
        wood[0],
        wood[3], wood[2],
        wood[2], wood[3], wood[2],
        wood[2], wood[3], wood[2],
        wood[2], wood[2], wood[2],
        wood[2], wood[3], wood[2],
        wood[2], wood[2], wood[2],
        wood[2], wood[2], wood[1],
        wood[2], wood[1], wood[1],
        wood[2], wood[1],
        wood[0],
    ]
    for x, c in enumerate(row_y11):
        put_px(img, x, 11, c)

    # Raised bottom rail (y=12) and corner rack feet (y=12..13)
    put_px(img, 0, 12, wood[0])
    put_px(img, 1, 12, wood[3])
    put_px(img, 2, 12, wood[2])
    fill_span(img, 3, 23, 12, wood[0])
    put_px(img, 24, 12, wood[2])
    put_px(img, 25, 12, wood[1])
    put_px(img, 26, 12, wood[0])

    put_px(img, 1, 13, wood[0])
    put_px(img, 2, 13, wood[0])
    put_px(img, 24, 13, wood[0])
    put_px(img, 25, 13, wood[0])

    # 3. Four large round lawn bowls in distinct colors seated in the wooden rack
    bowls = [
        (4, 4, PALETTE["red"]),
        (10, 4, PALETTE["yellow"]),
        (16, 4, PALETTE["green"]),
        (22, 4, PALETTE["blue"]),
    ]
    for cx, cy, ramp in bowls:
        draw_large_bowl(img, cx, cy, ramp, white[6])

    # 4. Small round white jack ball (4x4 circle) beside the rack on the grass
    put_px(img, 29, 9, white[0])
    put_px(img, 30, 9, white[0])

    put_px(img, 28, 10, white[0])
    put_px(img, 29, 10, white[6])
    put_px(img, 30, 10, white[5])
    put_px(img, 31, 10, white[0])

    put_px(img, 28, 11, white[0])
    put_px(img, 29, 11, white[4])
    put_px(img, 30, 11, white[2])
    put_px(img, 31, 11, white[0])

    put_px(img, 29, 12, white[0])
    put_px(img, 30, 12, white[0])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_fa_court_vommels()
    verify_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-court-vommels.png"), format="PNG")


if __name__ == "__main__":
    main()