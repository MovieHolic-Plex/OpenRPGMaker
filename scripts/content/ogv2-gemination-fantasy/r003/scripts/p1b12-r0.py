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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(c)[:3]
    for ramp in PALETTE.values()
    for c in ramp
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def hline(draw: ImageDraw.ImageDraw, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    draw.line([(x0, y), (x1, y)], fill=color)


def put_row(img: Image.Image, y: int, x_start: int, colors: list[tuple[int, int, int, int]]) -> None:
    for offset, col in enumerate(colors):
        img.putpixel((x_start + offset, y), col)


def draw_rosehead_watering_can() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    R0, R1, R2, R3, R4, R5 = [c("red", i) for i in range(6)]
    Y0, Y1, Y2, Y3, Y4, Y5 = [c("yellow", i) for i in range(6)]
    I0, I1 = c("ink", 0), c("ink", 1)
    S0, S1 = c("asphalt", 0), c("asphalt", 1)

    # 1. Soft opaque contact shadow beneath the cylinder base and spout root
    put_row(img, 14, 5, [S1, S0])
    put_row(img, 14, 15, [S0, S0, S1, S1])
    img.putpixel((6, 15), S1)
    hline(draw, 15, 7, 14, S0)
    put_row(img, 15, 15, [S1, S1])

    # 2. Cylindrical rose-red tin body (x=5..16, y=4..14)
    # Front cylinder wall (y=9..14) shaded with top-left light and a stamped horizontal rib at y=10
    put_row(img, 9, 5, [R0, R2, R4, R4, R3, R3, R3, R2, R2, R1, R1, R0])
    put_row(img, 10, 5, [R0, R3, R5, R5, R4, R4, R4, R3, R3, R2, R1, R0])
    put_row(img, 11, 5, [R1, R2, R4, R4, R3, R3, R3, R2, R2, R1, R1, R1])
    put_row(img, 12, 5, [R0, R2, R4, R3, R3, R3, R2, R2, R1, R1, R1, R1])
    put_row(img, 13, 5, [R0, R0, R3, R3, R2, R2, R2, R1, R1, R1, R0, R0])
    hline(draw, 14, 7, 14, R0)

    # 3/4 elliptical top plane (y=4..8) with dark oval filling hole (x=8..12, y=5..7)
    hline(draw, 4, 7, 11, R0)
    put_row(img, 4, 12, [R2, R3, R0])
    put_row(img, 5, 6, [R0, R5, R4, R0, I0, R0, R4, R4, R3, R0])
    put_row(img, 6, 5, [R0, R5, R4, R0, I0, I0, I1, R0, R4, R3, R2, R0])
    put_row(img, 7, 5, [R0, R4, R5, R4, R0, I0, R0, R4, R3, R2, R1, R0])
    put_row(img, 8, 5, [R0, R3, R5, R5, R5, R4, R4, R3, R3, R2, R1, R0])

    # 3. Continuous loop handle arching over the dark oval filling hole and down the back
    hline(draw, 0, 5, 12, R0)
    put_row(img, 1, 3, [R0, R0, R4, R5, R5, R4, R4, R3, R3, R2, R0])
    put_row(img, 2, 2, [R0, R4, R4, R0, R0, R0, R0, R0, R0, R0, R3, R2, R0])
    put_row(img, 3, 1, [R0, R4, R0])
    put_row(img, 3, 12, [R0, R3, R0])

    # Rear grip loop (leaving x=3..5 transparent inside the loop)
    for y_pos in (4, 5, 6):
        put_row(img, y_pos, 0, [R0, R4, R0])
    for y_pos in (7, 8):
        put_row(img, y_pos, 0, [R0, R3, R0])
    put_row(img, 9, 1, [R0, R3, R0])
    put_row(img, 10, 1, [R0, R3, R2, R0])
    put_row(img, 11, 2, [R0, R2, R2])
    put_row(img, 12, 3, [R0, R0])

    # 4. Long sloping spout rising from lower-right body up-right toward the brass rose head
    put_row(img, 13, 17, [R0, R0])
    put_row(img, 12, 17, [R2, R1, R0])
    put_row(img, 11, 17, [R3, R3, R1, R0])
    put_row(img, 10, 17, [R0, R4, R3, R1, R0])
    put_row(img, 9, 18, [R0, R4, R3, R1, R0])
    put_row(img, 8, 19, [R0, R5, R3, R1, R0])
    put_row(img, 7, 20, [R0, R4, R2, R1])
    put_row(img, 6, 21, [R0, R4, R2])
    img.putpixel((22, 5), R0)

    # 5. Flared brass ferrule and 3/4 angled perforated brass disk (rose head) at x=23..30, y=1..7
    hline(draw, 1, 26, 29, Y0)
    put_row(img, 2, 25, [Y0, Y5, Y4, Y5, Y3, Y0])
    put_row(img, 3, 24, [Y0, Y4, Y0, Y5, Y0, Y4, Y0])
    put_row(img, 4, 23, [Y0, Y4, Y3, Y4, Y0, Y4, Y3, Y0])
    put_row(img, 5, 23, [Y3, Y3, Y2, Y0, Y4, Y0, Y3, Y0])
    put_row(img, 6, 24, [Y2, Y1, Y3, Y3, Y2, Y2, Y0])
    hline(draw, 7, 24, 29, Y0)

    return img


def draw_melon_cloche() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    G0, G1, G2, G3, G4, G5, G6 = [c("glass", i) for i in range(7)]
    W5, W6 = c("white", 5), c("white", 6)
    Y0, Y1, Y2, Y3, Y4, Y5 = [c("yellow", i) for i in range(6)]
    ST1 = c("straw", 1)
    M1 = c("moss", 1)
    S0, S1 = c("asphalt", 0), c("asphalt", 1)

    # 1. Soft opaque contact shadow under the elliptical glass rim
    put_row(img, 14, 2, [S1, S0])
    put_row(img, 14, 12, [S0, S1])
    img.putpixel((4, 15), S1)
    hline(draw, 15, 5, 10, S0)
    img.putpixel((11, 15), S1)

    # 2. Round top glass knob (x=6..9, y=0..2) and upper dome shoulder (y=2..5)
    put_row(img, 0, 7, [G0, G0])
    put_row(img, 1, 6, [G0, W6, G4, G0])
    put_row(img, 2, 5, [G0, G0, G3, G2, G0, G0])
    put_row(img, 3, 3, [G0, G0, W6, G5, G4, G4, G3, G2, G0, G0])
    put_row(img, 4, 2, [G0, G5, W6, G6, G4, G4, G4, G3, G3, G2, G1, G0])

    # 3. Clear blue glass bell walls (y=5..10, x=1..14) surrounding the melon interior
    put_row(img, 5, 1, [G0, G4, W6, G4, G4, Y0, Y0, Y0, Y0, G3, G3, G2, G1, G0])
    for y_pos in range(6, 11):
        img.putpixel((1, y_pos), G0)
        img.putpixel((2, y_pos), W6)
        img.putpixel((14, y_pos), G0)

    # Clear blue glass side buffers with subtle back-rim refraction at y=9..10
    for y_pos in (6, 7, 8):
        img.putpixel((3, y_pos), G4)
        put_row(img, y_pos, 12, [G3, G2])
    img.putpixel((4, 6), G4)
    img.putpixel((11, 6), G3)
    img.putpixel((3, 9), G3)
    put_row(img, 9, 12, [G2, G1])
    img.putpixel((3, 10), G5)
    put_row(img, 10, 12, [G4, G2])

    # 4. Striped yellow melon in 3/4 view inside the glass bell (x=4..11, y=5..11)
    # Visible upper crown with stem dimple at (7, 6) and curved meridian stripes
    put_row(img, 6, 5, [Y0, Y5, M1, Y4, Y1, Y0])
    put_row(img, 7, 4, [Y0, Y5, Y1, Y5, Y4, ST1, Y3, Y0])
    put_row(img, 8, 4, [Y0, Y4, ST1, Y5, Y4, ST1, Y3, Y0])
    put_row(img, 9, 4, [Y0, Y4, Y1, Y4, Y3, ST1, Y2, Y0])
    put_row(img, 10, 4, [Y0, Y3, Y1, Y3, Y3, Y1, Y2, Y0])
    put_row(img, 11, 5, [Y0, Y2, Y1, Y2, Y1, Y0])

    # 5. Flared 3/4 elliptical front glass rim (y=11..14) with continuous white highlight curve
    put_row(img, 11, 0, [G0, G4, W6, G5, G3])
    put_row(img, 11, 11, [G3, G3, G2, G2, G0])
    put_row(img, 12, 0, [G0, G0, G4, W6, W6, G6, G4, G4, G4, G3, G3, G3, G2, G1, G0, G0])
    put_row(img, 13, 2, [G0, G0, G5, W6, W6, W5, G6, G5, G4, G2, G0, G0])
    hline(draw, 14, 4, 11, G0)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-rosehead-watering-can", (32, 16), draw_rosehead_watering_can()),
        ("fa-melon-cloche", (16, 16), draw_melon_cloche()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()