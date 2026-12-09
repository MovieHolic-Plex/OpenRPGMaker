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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def put_row(img: Image.Image, x0: int, y: int, colors: list[tuple[int, int, int, int]]) -> None:
    for i, c in enumerate(colors):
        px(img, x0 + i, y, c)


def draw_bismuth_boulder() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    A = PAL["asphalt"]
    K = PAL["kuro"]
    INK = PAL["ink"]
    OR = PAL["orange"]
    YL = PAL["yellow"]
    PK = PAL["pink"]
    TL = PAL["teal"]
    BL = PAL["blue"]
    NV = PAL["navy"]

    # 1. Soft opaque contact shadow beneath the rough rock base (shifted slightly down-right)
    hline(img, 4, 28, 27, K[0])
    hline(img, 3, 29, 28, K[0])
    hline(img, 5, 27, 29, K[0])
    hline(img, 10, 23, 30, K[0])
    hline(img, 13, 20, 30, INK[0])

    # 2. Rough charcoal/grey rock boulder silhouette & dark outline foundation
    rock_poly = [
        (3, 13), (5, 13), (7, 17), (24, 17),
        (26, 14), (28, 15), (29, 17), (29, 23),
        (28, 26), (24, 27), (19, 29), (13, 29),
        (7, 28), (3, 26), (2, 23), (2, 15),
    ]
    draw.polygon(rock_poly, fill=A[0], outline=A[0])

    # Outer bottom-right boulder outline in deepest charcoal kuro[0]
    vline(img, 29, 17, 23, K[0])
    hline(img, 24, 27, 27, K[0])
    hline(img, 13, 19, 29, K[0])
    hline(img, 7, 12, 28, K[0])
    px(img, 28, 24, K[0])
    px(img, 28, 25, K[0])
    px(img, 28, 26, K[0])
    px(img, 3, 25, K[0])
    px(img, 3, 26, K[0])

    # Left craggy boulder shoulder (top-left lit grey stone facets)
    draw.rectangle([3, 14, 5, 19], fill=A[3])
    px(img, 3, 14, K[6])
    px(img, 4, 14, A[5])
    px(img, 3, 15, A[5])
    px(img, 4, 15, A[5])
    px(img, 3, 16, A[5])
    px(img, 4, 16, A[4])
    px(img, 3, 17, A[4])
    px(img, 3, 18, A[4])
    # Fracture crease separating upper-left crag from lower-left rock toe
    put_row(img, 3, 20, [A[1], A[1], A[0]])
    draw.rectangle([3, 21, 8, 26], fill=A[2])
    put_row(img, 4, 21, [A[5], A[5], A[4]])
    put_row(img, 3, 22, [A[4], A[3], A[3], A[3]])
    put_row(img, 3, 23, [A[3], A[3], A[3], A[2], A[2]])
    hline(img, 4, 8, 26, A[1])
    hline(img, 7, 11, 27, A[1])

    # Center-left fractured boulder slab & rubble toe
    draw.rectangle([8, 20, 15, 27], fill=A[2])
    hline(img, 9, 17, 20, A[1])
    put_row(img, 9, 21, [A[4], K[6], K[6], A[5], A[5], A[4]])
    put_row(img, 9, 22, [A[3], A[4], A[4], A[3], A[3], A[3]])
    put_row(img, 9, 23, [A[3], A[3], A[3], A[3], A[2], A[2]])
    put_row(img, 8, 24, [A[4], A[4], A[3], A[2], A[2], A[2]])
    put_row(img, 8, 25, [A[3], A[3], A[2], A[2], A[1], A[1]])
    put_row(img, 8, 26, [A[2], A[2], A[1], A[1], A[1], A[1]])

    # Jagged diagonal rock crack down the front boulder foot
    for cx, cy in [(15, 21), (15, 22), (16, 23), (16, 24), (15, 25), (15, 26), (15, 27), (15, 28)]:
        px(img, cx, cy, A[0])

    # Center-right shaded boulder slab
    draw.rectangle([16, 21, 23, 27], fill=A[2])
    put_row(img, 16, 21, [A[4], A[4], A[3], A[3], A[2]])
    put_row(img, 16, 22, [A[3], A[3], A[2], A[2], A[2], A[1]])
    put_row(img, 17, 23, [A[2], A[2], A[2], A[1], A[1], A[1]])
    put_row(img, 17, 24, [A[3], A[3], A[2], A[1], A[1], A[1]])
    hline(img, 16, 22, 26, A[1])
    hline(img, 16, 21, 27, A[1])
    hline(img, 14, 19, 28, A[1])

    # Right boulder shoulder & lower-right rubble chunk
    draw.rectangle([25, 15, 28, 25], fill=A[2])
    put_row(img, 26, 15, [A[4], A[3]])
    put_row(img, 26, 16, [A[4], A[3], A[1]])
    put_row(img, 26, 17, [A[3], A[2], A[1]])
    put_row(img, 26, 18, [A[2], A[2], A[1]])
    put_row(img, 25, 19, [A[2], A[1], A[1], K[1]])
    # Diagonal crevice across right rock flank
    for cx, cy in [(24, 21), (25, 21), (26, 22), (27, 22)]:
        px(img, cx, cy, K[0])
    put_row(img, 24, 22, [A[3], A[3]])
    put_row(img, 24, 23, [A[2], A[2], A[1], A[1]])
    put_row(img, 23, 24, [A[2], A[1], A[1], K[1], K[1]])
    put_row(img, 23, 25, [A[1], A[1], K[1], K[1], K[1]])
    hline(img, 23, 27, 26, K[1])

    # 3. Cluster of stepped staircase-like Bismuth Hopper Crystals growing from the rock top

    # --- Crystal Tower B (Right offset teal-blue-violet hopper crystal, x=19..27, y=5..19) ---
    put_row(img, 20, 5, [TL[0], TL[0], TL[0], BL[0], BL[0], BL[0], BL[0]])
    vline(img, 27, 6, 9, BL[0])
    vline(img, 27, 10, 12, PK[0])

    # Foreshortened 3/4 horizontal top plane of Tower B (7x5) with nested square hollow
    put_row(img, 20, 6, [TL[5], TL[4], TL[4], BL[5], BL[4], BL[4], BL[3]])
    put_row(img, 20, 7, [TL[4], TL[1], BL[1], BL[1], BL[1], NV[1], BL[3]])
    put_row(img, 20, 8, [TL[4], YL[4], INK[1], INK[0], INK[0], PK[3], PK[3]])
    put_row(img, 20, 9, [TL[4], YL[4], OR[4], PK[4], PK[3], PK[2], PK[3]])
    put_row(img, 20, 10, [TL[4], TL[3], BL[4], BL[1], PK[4], PK[3], PK[2]])

    # Stepped staircase front ledges of Tower B
    put_row(img, 20, 11, [TL[1], BL[2], BL[1], BL[0], PK[2], PK[1], INK[1]])
    put_row(img, 20, 12, [TL[2], BL[3], BL[2], BL[1], PK[2], NV[2], INK[1]])
    # Outward-stepping pink-gold mid terrace on Tower B
    put_row(img, 19, 13, [PK[5], PK[4], PK[4], YL[4], OR[4], PK[3], PK[2], PK[0]])
    put_row(img, 19, 14, [PK[3], PK[2], PK[2], OR[3], OR[2], PK[2], PK[1]])
    put_row(img, 19, 15, [PK[1], INK[2], INK[1], OR[1], OR[0], A[0]])
    # Outward-stepping lower teal-blue terrace on Tower B
    put_row(img, 19, 16, [TL[5], TL[4], TL[4], BL[4], BL[3]])
    put_row(img, 19, 17, [TL[3], TL[2], BL[3], BL[2], NV[2]])
    put_row(img, 19, 18, [TL[2], TL[1], BL[2], BL[1]])
    put_row(img, 19, 19, [TL[1], TL[0], BL[0]])

    # --- Crystal Tower A (Main tall upper-center hopper crystal, x=7..19, y=2..11) ---
    put_row(img, 8, 2, [OR[0], OR[0], OR[0], OR[0], OR[0], PK[0], PK[0], PK[0], PK[0], PK[0], PK[0]])
    vline(img, 7, 3, 5, OR[0])
    vline(img, 7, 6, 8, TL[0])
    px(img, 19, 3, PK[0])
    px(img, 19, 4, PK[0])
    px(img, 19, 5, TL[0])
    vline(img, 19, 6, 10, BL[0])
    px(img, 19, 11, TL[0])
    px(img, 19, 12, BL[0])

    # Foreshortened 3/4 horizontal top plane of Tower A (11x6) with 3-tier nested spiral hollow
    put_row(img, 8, 3, [YL[5], YL[5], YL[4], OR[4], OR[4], PK[5], PK[4], PK[4], PK[3], PK[3], PK[3]])
    put_row(img, 8, 4, [YL[5], OR[2], OR[2], OR[2], PK[2], PK[2], PK[2], PK[1], PK[1], PK[1], PK[3]])
    put_row(img, 8, 5, [YL[4], TL[5], TL[5], TL[4], TL[4], TL[4], BL[4], BL[4], BL[3], BL[3], BL[4]])
    put_row(img, 8, 6, [TL[5], TL[4], TL[1], INK[1], INK[0], INK[0], INK[0], BL[1], NV[1], BL[3], BL[3]])
    put_row(img, 8, 7, [TL[5], TL[4], TL[4], YL[4], YL[4], TL[1], BL[3], PK[3], PK[3], BL[2], BL[3]])
    put_row(img, 8, 8, [TL[5], TL[4], YL[5], YL[4], OR[4], TL[1], PK[4], PK[4], BL[4], BL[3], BL[3]])

    # Upper riser under Tower A crown (with vertical hopper notch groove at x=13)
    put_row(img, 12, 9, [OR[2], TL[0], PK[2], PK[2], BL[2], BL[2], BL[1]])
    put_row(img, 12, 10, [OR[3], TL[1], PK[3], PK[2], BL[3], BL[2], NV[2]])
    put_row(img, 12, 11, [OR[1], TL[0], PK[1], INK[1], BL[1], NV[1], BL[0]])

    # Broad Mid Teal-Gold-Blue Staircase Ledge (x=12..18, y=12..15)
    put_row(img, 12, 12, [YL[5], TL[5], TL[5], TL[4], TL[4], BL[4], BL[3]])
    put_row(img, 12, 13, [OR[3], TL[3], TL[3], TL[2], TL[2], BL[3], BL[2]])
    put_row(img, 12, 14, [TL[2], TL[2], TL[2], TL[1], BL[2], BL[1], NV[1]])
    put_row(img, 12, 15, [OR[0], TL[0], TL[0], PK[0], PK[0], INK[0], BL[0]])

    # Broad Lower Copper-Gold-Violet Staircase Ledges (x=10..18, y=16..20)
    px(img, 11, 15, OR[0])
    put_row(img, 11, 16, [YL[5], YL[5], OR[5], OR[4], OR[4], PK[4], PK[3], TL[0]])
    put_row(img, 10, 17, [OR[0], OR[4], OR[3], OR[3], OR[3], PK[3], PK[2], PK[2], TL[0]])
    put_row(img, 9, 18, [OR[0], YL[4], OR[4], OR[3], OR[2], PK[2], PK[2], PK[1], INK[2], TL[0]])
    put_row(img, 9, 19, [A[0], OR[3], OR[2], OR[2], OR[1], PK[1], INK[2], INK[1], INK[1], TL[0]])
    put_row(img, 10, 20, [A[0], OR[1], OR[0], A[0], INK[1], INK[0], A[0], A[1]])

    # --- Crystal Tower C (Left offset gold-pink-teal hopper crystal, x=4..12, y=9..18) ---
    put_row(img, 5, 9, [OR[0], OR[0], OR[0], OR[0], PK[0], PK[0], PK[0]])
    vline(img, 4, 10, 14, OR[0])
    px(img, 4, 15, TL[0])
    vline(img, 12, 10, 11, PK[0])

    # Foreshortened 3/4 horizontal top plane of Tower C (7x4) with nested square hollow
    put_row(img, 5, 10, [YL[5], YL[5], YL[4], OR[4], OR[4], PK[4], PK[3]])
    put_row(img, 5, 11, [YL[5], OR[2], TL[4], INK[0], INK[0], PK[2], PK[3]])
    put_row(img, 5, 12, [OR[4], YL[4], TL[4], TL[3], BL[3], PK[2], PK[2]])
    put_row(img, 5, 13, [OR[4], OR[4], PK[4], PK[4], PK[1], PK[3], PK[2]])

    # Stepped staircase front ledges of Tower C
    put_row(img, 5, 14, [OR[2], OR[2], PK[2], PK[2], PK[1], PK[1], PK[0]])
    put_row(img, 5, 15, [YL[5], YL[4], TL[5], TL[4], TL[4], TL[3], TL[0]])
    put_row(img, 5, 16, [OR[3], TL[3], TL[3], TL[2], TL[2], TL[1]])
    put_row(img, 7, 17, [TL[2], TL[2], TL[1]])
    put_row(img, 8, 18, [TL[1], TL[0]])

    # 4. Foreground overlapping craggy grey stone teeth gripping the crystal mass
    # Left stone tooth (x=4..8, y=17..20)
    put_row(img, 5, 17, [A[0], A[0]])
    put_row(img, 5, 18, [K[6], A[5], A[0]])
    put_row(img, 5, 19, [A[4], A[3], A[4], A[0]])
    put_row(img, 5, 20, [A[3], A[3], A[2], A[1]])

    # Right stone tooth (x=22..26, y=15..20)
    px(img, 24, 15, A[0])
    put_row(img, 23, 16, [A[0], A[5], A[4]])
    put_row(img, 22, 17, [A[0], A[4], A[3], A[2]])
    put_row(img, 22, 18, [A[0], A[3], A[2], A[2]])
    put_row(img, 21, 19, [A[0], A[2], A[2], A[1], A[1]])
    put_row(img, 20, 20, [A[0], A[3], A[2], A[1], A[1]])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                    )

    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-bismuth-boulder": (draw_bismuth_boulder(), (32, 32)),
    }

    for sprite_id, (sprite_img, size) in sprites.items():
        validate_sprite(sprite_img, expected_size=size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()