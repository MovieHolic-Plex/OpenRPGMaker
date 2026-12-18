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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols
}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def set_row(img: Image.Image, x0: int, y: int, colors: list[tuple[int, int, int, int]]) -> None:
    for i, c in enumerate(colors):
        set_px(img, x0 + i, y, c)


def fill_span(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def draw_sunflower_seed_bin() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    W = RAMPS["wood"]
    C = RAMPS["cedar"]
    S = RAMPS["steel"]
    K = RAMPS["kuro"]
    WH = RAMPS["white"]
    Y = RAMPS["yellow"]
    OR = RAMPS["orange"]
    F = RAMPS["foliage"]
    AS = RAMPS["asphalt"]

    # 1. Ground contact shadow (shifted slightly bottom-right from top-left light)
    set_px(img, 4, 13, AS[1])
    fill_span(img, 5, 7, 14, AS[1])
    fill_span(img, 15, 16, 14, AS[0])
    fill_span(img, 7, 8, 15, AS[1])
    fill_span(img, 9, 27, 15, AS[0])
    fill_span(img, 28, 29, 15, AS[1])

    # 2. Round wooden seed bin (x=1..21, y=0..14)
    # Top rim back curve (y=0..2)
    fill_span(img, 7, 15, 0, W[0])

    fill_span(img, 4, 6, 1, W[0])
    set_row(img, 7, 1, [C[4], C[5], C[5], C[4], C[4], W[6], W[5], W[5], W[4]])
    fill_span(img, 16, 18, 1, W[0])

    set_row(img, 2, 2, [W[0], W[0], C[5], C[4], W[3]])
    set_row(img, 16, 2, [W[2], W[4], W[4], W[0], W[0]])

    # Rim left & right curves (y=3..6)
    set_row(img, 1, 3, [W[0], C[5], C[4]])
    set_row(img, 19, 3, [W[4], W[3], W[0]])

    set_row(img, 1, 4, [W[0], C[5]])
    set_row(img, 20, 4, [W[3], W[0]])

    set_row(img, 1, 5, [W[0], C[5], C[4]])
    set_row(img, 19, 5, [W[3], W[2], W[0]])

    set_row(img, 1, 6, [W[0], W[4], W[2], C[5], C[5], C[4]])
    set_row(img, 16, 6, [W[4], W[4], W[3], W[2], W[1], W[0]])

    # Front rim highlight & under-rim shadow transitions (y=7)
    set_row(img, 1, 7, [W[0], W[4], W[5], W[2], W[1], W[2]])
    set_row(img, 7, 7, [C[5], C[5], C[4], C[4], W[6], W[6], W[5], W[5], W[4]])
    set_row(img, 16, 7, [W[1], W[1], W[1], W[2], W[1], W[0]])

    # Striped black-and-white sunflower seed heap inside bin opening (y=2..6)
    # 2px white/grey seed stripes staggered across dark charcoal hulls with dome shading
    set_row(img, 7, 2, [K[1], WH[4], WH[5], K[1], K[0], WH[5], WH[3], K[1], K[0]])
    set_row(
        img,
        4,
        3,
        [K[0], WH[4], WH[5], K[1], K[2], WH[6], WH[5], K[0], K[1], WH[4], WH[3], K[0], WH[3], WH[2], K[0]],
    )
    set_row(
        img,
        3,
        4,
        [
            K[0],
            WH[3],
            K[1],
            K[0],
            WH[5],
            WH[4],
            K[1],
            K[0],
            WH[5],
            WH[4],
            K[0],
            WH[4],
            WH[2],
            K[1],
            K[0],
            WH[2],
            K[0],
        ],
    )
    set_row(
        img,
        4,
        5,
        [K[0], WH[4], WH[3], K[0], K[1], WH[4], WH[3], K[0], WH[3], WH[2], K[1], K[0], WH[3], WH[1], K[0]],
    )
    set_row(img, 7, 6, [K[0], WH[3], WH[2], K[0], K[1], WH[2], WH[1], K[0], K[0]])

    # Front wooden tub wall: vertical staves, curved steel hoop, and bottom contour (y=8..14)
    # y=8: steel hoop ends at sides, upper staves, under-rim shadow in center
    set_row(
        img,
        1,
        8,
        [
            S[0], S[4], S[5], W[6], W[3], W[6],
            W[2], W[2], W[1], W[2], W[1], W[1], W[1], W[1], W[1],
            W[2], W[1], W[1], S[2], S[1], S[0],
        ],
    )

    # y=9: slight inward tub taper (x=2..20), curved steel hoop on left/right flanks, center staves
    set_row(
        img,
        2,
        9,
        [
            W[0], W[4], S[5], S[6], S[4],
            W[6], W[5], W[2], W[5], W[5], W[4], W[2], W[4], W[3],
            S[2], S[2], S[1], W[1], W[0],
        ],
    )

    # y=10: lower-left staves, center steel hoop with bright rivet, right shaded staves
    set_row(
        img,
        2,
        10,
        [
            W[0], W[4], W[5], W[3], W[6],
            S[5], S[4], S[4], S[6], S[3], S[3], S[2], S[2], S[1],
            W[2], W[1], W[1], W[1], W[0],
        ],
    )

    # y=11: lower wooden staves across cylinder
    set_row(
        img,
        2,
        11,
        [
            W[0], W[4], W[5], W[3], W[6], W[5], W[5],
            W[2], W[5], W[4], W[4], W[2], W[3], W[3], W[2],
            W[1], W[1], W[1], W[0],
        ],
    )

    # y=12: curved bottom outline stepping inward
    set_row(
        img,
        3,
        12,
        [
            W[0], W[0], W[3], W[5], W[5], W[4],
            W[2], W[4], W[4], W[3], W[2], W[3], W[2], W[1],
            W[1], W[0], W[0],
        ],
    )

    # y=13: lower bottom curve
    set_row(
        img,
        5,
        13,
        [W[0], W[0], W[0], W[4], W[2], W[4], W[3], W[3], W[2], W[2], W[0], W[0], W[0]],
    )

    # y=14: frontmost bottom outline
    fill_span(img, 8, 14, 14, W[0])

    # 3. Small green calyx/leaves tucked behind the leaning sunflower head
    # Upper-right leaf tip
    set_row(img, 28, 3, [F[0], F[0]])
    set_row(img, 29, 4, [F[5], F[0]])
    set_px(img, 30, 5, F[0])

    # Lower-left leaf bract between bin base and sunflower
    set_px(img, 18, 12, F[0])
    set_row(img, 17, 13, [F[0], F[4]])
    set_row(img, 17, 14, [F[0], F[3], F[2], F[0], F[0], F[0]])

    # Lower-right resting leaf
    set_px(img, 30, 12, F[0])
    set_row(img, 29, 13, [F[4], F[0]])
    set_row(img, 27, 14, [F[0], F[3], F[2], F[0]])

    # 4. Sunflower head leaning against the bin's right side (x=18..30, y=3..14)
    # 8 distinct notched golden-yellow petals surrounding a 5x5 dark seed disc at (22..26, 7..11)
    # y=3: top petal tip
    set_px(img, 24, 3, Y[0])

    # y=4: top-left, top, and top-right petal tips with dark outline notches
    set_row(img, 20, 4, [Y[0], Y[0], Y[0], Y[0], Y[5], Y[0], Y[0], Y[0], Y[0]])

    # y=5: sunlit upper petals
    set_row(img, 19, 5, [Y[0], Y[5], Y[5], Y[2], Y[5], Y[4], Y[3], Y[2], Y[4], Y[4], Y[0]])

    # y=6: upper petal bases converging on center disc
    set_row(img, 19, 6, [Y[0], Y[5], Y[4], Y[3], Y[4], Y[4], OR[3], Y[3], Y[4], Y[3], Y[0]])

    # y=7: side petal notches + top edge of dark brown seed disc (x=23..25)
    set_row(img, 19, 7, [Y[0], Y[0], Y[3], OR[3], W[2], W[3], W[1], OR[3], Y[3], Y[0], Y[0]])

    # y=8: left petal + center seed disc + right petal
    set_row(img, 18, 8, [Y[0], Y[5], Y[4], Y[3], W[2], OR[2], W[1], W[2], W[0], Y[3], Y[4], Y[3], Y[0]])

    # y=9: mid-horizontal across left petal, textured dark seed disc, and right petal
    set_row(img, 18, 9, [Y[0], Y[4], Y[4], OR[3], W[1], W[2], W[0], W[3], W[1], OR[3], Y[3], Y[3], Y[0]])

    # y=10: lower side petal notches + lower seed disc
    set_row(img, 19, 10, [Y[0], Y[2], Y[3], W[1], W[0], W[2], W[1], W[0], Y[2], Y[2], Y[0]])

    # y=11: bottom-left petal + bottom edge of seed disc + bottom-right petal
    set_row(img, 19, 11, [Y[0], Y[4], Y[3], OR[3], W[0], W[1], W[0], OR[2], Y[3], Y[2], Y[0]])

    # y=12: lower three petals separated by warm radial creases
    set_row(img, 19, 12, [Y[0], Y[3], Y[4], Y[2], OR[3], Y[3], Y[2], Y[2], Y[3], Y[2], Y[0]])

    # y=13: lower petal tips with notches
    set_row(img, 19, 13, [Y[0], Y[3], Y[0], Y[0], Y[3], Y[4], Y[2], Y[0], Y[2], Y[0]])

    # y=14: bottom petal outline resting on ground
    set_row(img, 23, 14, [Y[0], Y[0], Y[0]])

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
                raise ValueError(f"Off-palette RGB ({r}, {g}, {b}) at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_sunflower_seed_bin()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-sunflower-seed-bin.png"))


if __name__ == "__main__":
    main()