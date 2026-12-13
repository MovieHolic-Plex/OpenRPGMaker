import os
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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        set_px(img, x, y, color)


def draw_roll(img: Image.Image, rx: int, ry: int) -> None:
    """Draw a plump 5x5 golden round bread roll in 3/4 top-left lighting."""
    b0, b1, b2, b3, b4, b5 = RAMPS["orange"]
    b6 = RAMPS["yellow"][5]

    # Top and bottom 3px crust outlines
    set_px(img, rx + 1, ry + 0, b1)
    set_px(img, rx + 2, ry + 0, b1)
    set_px(img, rx + 3, ry + 0, b0)
    hline(img, rx + 1, rx + 3, ry + 4, b0)

    # Left and right 3px crust outlines
    set_px(img, rx + 0, ry + 1, b1)
    set_px(img, rx + 0, ry + 2, b1)
    set_px(img, rx + 0, ry + 3, b0)
    vline(img, rx + 4, ry + 1, ry + 3, b0)

    # 3x3 glossy rounded golden bun interior
    set_px(img, rx + 1, ry + 1, b6)
    set_px(img, rx + 2, ry + 1, b6)
    set_px(img, rx + 3, ry + 1, b4)

    set_px(img, rx + 1, ry + 2, b5)
    set_px(img, rx + 2, ry + 2, b4)
    set_px(img, rx + 3, ry + 2, b3)

    set_px(img, rx + 1, ry + 3, b3)
    set_px(img, rx + 2, ry + 3, b2)
    set_px(img, rx + 3, ry + 3, b2)


def draw_grape_outline(img: Image.Image, gx: int, gy: int) -> None:
    g0 = RAMPS["navy"][0]
    hline(img, gx, gx + 1, gy - 1, g0)
    hline(img, gx, gx + 1, gy + 2, g0)
    vline(img, gx - 1, gy, gy + 1, g0)
    vline(img, gx + 2, gy, gy + 1, g0)


def draw_grape_body(img: Image.Image, gx: int, gy: int) -> None:
    _, _, g2, g3, g4, g5 = RAMPS["navy"]
    set_px(img, gx, gy, g5)
    set_px(img, gx + 1, gy, g4)
    set_px(img, gx, gy + 1, g3)
    set_px(img, gx + 1, gy + 1, g2)


def build_cornucopia_loaf_sprite() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink0, ink1, _ = RAMPS["ink"]
    dw0, dw1, dw2, dw3, dw4, dw5 = RAMPS["darkwood"]
    b0, b1, b2, b3, b4, b5 = RAMPS["orange"]
    b6 = RAMPS["yellow"][5]
    r0, r1, r2, r3, r4, r5 = RAMPS["red"]
    f0, f1, _, f3, _, f5, f6 = RAMPS["foliage"]

    # 1. Soft opaque contact shadow beneath and to the right of the darkwood board
    set_px(img, 3, 15, ink1)
    hline(img, 4, 28, 15, ink0)
    set_px(img, 29, 15, ink1)
    set_px(img, 29, 14, ink0)
    set_px(img, 30, 14, ink1)
    set_px(img, 30, 13, ink0)
    set_px(img, 31, 13, ink1)
    vline(img, 31, 9, 12, ink0)
    set_px(img, 31, 8, ink1)

    # 2. Dark wooden serving board in 3/4 top-down view (top plane y=7..12, front face y=13..14)
    draw.rectangle([3, 7, 28, 12], fill=dw3)
    hline(img, 3, 28, 6, dw0)
    set_px(img, 2, 7, dw0)
    hline(img, 3, 24, 7, dw4)
    hline(img, 25, 28, 7, dw3)
    set_px(img, 29, 7, dw0)

    # Left & right vertical board borders + top-left bevel highlight
    vline(img, 1, 8, 12, dw0)
    vline(img, 2, 8, 11, dw4)
    vline(img, 29, 8, 11, dw2)
    vline(img, 30, 8, 12, dw0)

    # Subtle woodgrain streaks on visible top plane
    hline(img, 3, 5, 9, dw4)
    set_px(img, 4, 8, dw5)
    hline(img, 26, 28, 8, dw2)

    # Front rim of top plane (y=12) and vertical front thickness (y=13..14)
    set_px(img, 2, 12, dw2)
    hline(img, 3, 15, 12, dw4)
    hline(img, 16, 28, 12, dw3)
    set_px(img, 29, 12, dw1)

    set_px(img, 2, 13, dw0)
    hline(img, 3, 15, 13, dw2)
    hline(img, 5, 7, 13, dw3)
    hline(img, 16, 28, 13, dw1)
    hline(img, 17, 18, 13, dw2)
    set_px(img, 29, 13, dw0)

    hline(img, 3, 28, 14, dw0)

    # Cast shadows from loaf, rolls, and grapes onto the board's top surface
    hline(img, 4, 7, 10, dw2)
    hline(img, 5, 20, 11, dw1)
    hline(img, 7, 20, 12, dw2)
    hline(img, 20, 28, 11, dw1)
    hline(img, 21, 28, 12, dw1)
    vline(img, 29, 9, 11, dw1)

    # 3. Golden Cornucopia Loaf: curled narrow tip on left (x=2..10), flaring right (x=14..22)
    # Curled-back tip (y=2..4, x=3..8) leaving an open hook window at (x=6..8, y=5) and (7,6)
    hline(img, 4, 7, 2, b0)

    set_px(img, 3, 3, b0)
    set_px(img, 4, 3, b6)
    set_px(img, 5, 3, b5)
    set_px(img, 6, 3, b4)
    set_px(img, 7, 3, b5)
    set_px(img, 8, 3, b0)

    set_px(img, 2, 4, b0)
    set_px(img, 3, 4, b6)
    set_px(img, 4, 4, b4)
    hline(img, 5, 7, 4, b0)

    # Left bend sweeping down into lower horn body
    set_px(img, 2, 5, b0)
    set_px(img, 3, 5, b5)
    set_px(img, 4, 5, b3)
    set_px(img, 5, 5, b0)
    hline(img, 9, 10, 5, b0)

    set_px(img, 2, 6, b0)
    set_px(img, 3, 6, b5)
    set_px(img, 4, 6, b4)
    set_px(img, 5, 6, b3)
    set_px(img, 6, 6, b0)
    set_px(img, 7, 6, dw0)  # Dark hook recess inside curl
    set_px(img, 8, 6, b0)
    set_px(img, 9, 6, b6)
    set_px(img, 10, 6, b5)

    set_px(img, 2, 7, b0)
    hline(img, 3, 6, 7, b4)
    hline(img, 7, 9, 7, b5)
    set_px(img, 10, 7, b4)

    set_px(img, 3, 8, b0)
    hline(img, 4, 6, 8, b3)
    set_px(img, 7, 8, b2)  # Coiled dough crease
    hline(img, 8, 9, 8, b4)
    set_px(img, 10, 8, b3)

    set_px(img, 4, 9, b0)
    hline(img, 5, 6, 9, b2)
    set_px(img, 7, 9, b1)
    hline(img, 8, 9, 9, b3)
    set_px(img, 10, 9, b2)

    hline(img, 5, 7, 10, b0)
    hline(img, 8, 9, 10, b2)
    set_px(img, 10, 10, b1)

    hline(img, 8, 10, 11, b0)

    # Swelling right half of horn body (x=14..16)
    set_px(img, 14, 6, b5)
    set_px(img, 14, 7, b4)
    set_px(img, 14, 8, b4)
    set_px(img, 14, 9, b3)
    set_px(img, 14, 10, b2)

    set_px(img, 15, 5, b6)
    set_px(img, 15, 6, b5)
    set_px(img, 15, 7, b4)
    set_px(img, 15, 8, b4)
    set_px(img, 15, 9, b3)
    set_px(img, 15, 10, b2)
    set_px(img, 15, 11, b0)

    set_px(img, 16, 2, b0)
    set_px(img, 16, 3, b5)
    set_px(img, 16, 4, b5)
    set_px(img, 16, 5, b4)
    set_px(img, 16, 6, b3)  # Baked valley before braided collar
    set_px(img, 16, 7, b3)
    set_px(img, 16, 8, b2)
    set_px(img, 16, 9, b2)
    set_px(img, 16, 10, b1)
    set_px(img, 16, 11, b0)

    # Flared braided collar & wide open mouth (x=17..22, y=1..12)
    col17 = [b0, b6, b5, b3, b6, b5, b3, b5, b4, b3, b2, b0]
    col18 = [b0, b6, b4, b2, b5, b4, b2, b4, b3, b2, b2, b0]
    for idx, shade in enumerate(col17):
        set_px(img, 17, 1 + idx, shade)
    for idx, shade in enumerate(col18):
        set_px(img, 18, 1 + idx, shade)

    # Open mouth oval arch + dark toasted hollow interior (x=19..22)
    hline(img, 19, 21, 1, b0)
    set_px(img, 19, 2, b5)
    set_px(img, 20, 2, b4)
    set_px(img, 21, 2, b3)
    set_px(img, 22, 2, b0)

    set_px(img, 19, 3, b1)
    set_px(img, 20, 3, b0)
    set_px(img, 21, 3, b1)
    set_px(img, 22, 3, b0)

    for y in range(4, 11):
        set_px(img, 19, y, b0)
        set_px(img, 20, y, b0)
        set_px(img, 21, y, b1)

    set_px(img, 19, 11, b3)
    set_px(img, 20, 11, b2)
    set_px(img, 21, 11, b1)
    hline(img, 19, 21, 12, b0)

    # 4. Red Ribbon tied snugly around the horn's middle waist (x=9..15, y=2..12)
    # Top bow loops and center knot
    hline(img, 10, 11, 2, r0)
    hline(img, 13, 14, 2, r0)

    set_px(img, 9, 3, r0)
    set_px(img, 10, 3, r5)
    set_px(img, 11, 3, r4)
    set_px(img, 12, 3, r0)
    set_px(img, 13, 3, r4)
    set_px(img, 14, 3, r3)
    set_px(img, 15, 3, r0)

    set_px(img, 9, 4, r0)
    set_px(img, 10, 4, r3)
    set_px(img, 11, 4, r2)
    set_px(img, 12, 4, r5)
    set_px(img, 13, 4, r2)
    set_px(img, 14, 4, r1)
    set_px(img, 15, 4, r0)

    set_px(img, 10, 5, r0)
    set_px(img, 11, 5, r2)
    set_px(img, 12, 5, r3)
    set_px(img, 13, 5, r1)
    set_px(img, 14, 5, r0)

    # Wrapped waist band
    band_rows = [
        (6, (r3, r5, r2)),
        (7, (r3, r4, r2)),
        (8, (r2, r3, r1)),
        (9, (r2, r2, r1)),
    ]
    for y, (c1, c2, c3) in band_rows:
        set_px(img, 11, y, c1)
        set_px(img, 12, y, c2)
        set_px(img, 13, y, c3)

    # Two flaring ribbon tails at bottom front of waist
    set_px(img, 10, 10, r0)
    set_px(img, 11, 10, r3)
    set_px(img, 12, 10, r0)
    set_px(img, 13, 10, r2)
    set_px(img, 14, 10, r0)

    set_px(img, 9, 11, r0)
    set_px(img, 10, 11, r3)
    set_px(img, 11, 11, r0)
    set_px(img, 13, 11, r0)
    set_px(img, 14, 11, r2)
    set_px(img, 15, 11, r0)

    set_px(img, 10, 12, r0)
    set_px(img, 14, 12, r0)

    # 5. Spilling grapes, vine leaf, and three distinct round golden bread rolls
    # Upper grape cluster & tiny green grape leaf spilling over top-right mouth
    upper_grapes = [(24, 2), (26, 3), (25, 4)]
    for gx, gy in upper_grapes:
        draw_grape_outline(img, gx, gy)
    for gx, gy in upper_grapes:
        draw_grape_body(img, gx, gy)

    # Small fresh green grape leaf beside upper grapes
    set_px(img, 22, 2, f0)
    set_px(img, 23, 2, f6)
    set_px(img, 21, 3, f1)
    set_px(img, 22, 3, f5)
    set_px(img, 23, 3, f3)

    # Lower-mouth grape peeking out between braided lip and front roll
    draw_grape_outline(img, 19, 8)
    draw_grape_body(img, 19, 8)

    # Roll 3 (spilled rightmost onto the darkwood board)
    draw_roll(img, 25, 6)

    # Front-right grape tumbled onto the board beside Roll 2 and in front of Roll 3
    draw_grape_outline(img, 26, 10)
    draw_grape_body(img, 26, 10)
    # Restore Roll 3's crisp 3x3 lower golden row above the grape's top outline
    set_px(img, 26, 9, b3)
    set_px(img, 27, 9, b2)

    # Roll 1 (emerging half-out of the wide open horn mouth)
    draw_roll(img, 20, 4)

    # Roll 2 (foreground round roll resting on the board in front)
    draw_roll(img, 21, 8)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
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
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_cornucopia_loaf_sprite()
    validate_sprite(sprite, (32, 16))

    out_path = os.path.join(out_dir, "fa-market-ribboned-cornucopia-loaf.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()