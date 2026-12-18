import os
import sys
from PIL import Image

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


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PAL.values()
    for rgba in colors
}


def put(px, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 16:
        px[x, y] = color


def hspan(px, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, x, y, color)


def fill_rect(px, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(px, x, y, color)


def draw_caravan_ink_dye_blocks() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    tile = PAL["tile"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # -------------------------------------------------------------------------
    # 1. Soft opaque contact shadows under both objects (down-right bias)
    # -------------------------------------------------------------------------
    put(px, 4, 15, ink[1])
    hspan(px, 5, 15, 15, ink[0])
    put(px, 16, 15, ink[1])
    put(px, 16, 14, ink[0])

    put(px, 18, 14, ink[1])
    put(px, 29, 14, ink[1])
    hspan(px, 19, 28, 15, ink[0])
    put(px, 29, 15, ink[1])

    # -------------------------------------------------------------------------
    # 2. Stack of THREE square carved wooden printing blocks (left: x=1..15)
    #    Block 1 (bottom): x=3..15, front y=12..14, right top ledge y=9..11
    #    Block 2 (middle): x=1..13 (shifted 2px left), front y=9..11, left ledge y=3..8
    #    Block 3 (top):    x=3..15, top plane y=0..6, front y=7..8
    # -------------------------------------------------------------------------

    # --- Block 1 (bottom block: x=3..15) ---
    # Exposed right-hand top surface peeking out beside Block 2
    put(px, 14, 9, wood[3])
    put(px, 14, 10, wood[4])
    put(px, 14, 11, wood[4])
    for y in range(9, 12):
        put(px, 15, y, wood[0])

    # Front face of Block 1 (y=12..14)
    put(px, 3, 12, wood[0])
    hspan(px, 4, 7, 12, wood[5])
    hspan(px, 8, 12, 12, wood[4])
    put(px, 13, 12, wood[5])
    put(px, 14, 12, cedar[4])
    put(px, 15, 12, wood[0])

    put(px, 3, 13, wood[0])
    hspan(px, 4, 6, 13, wood[4])
    hspan(px, 7, 11, 13, wood[3])
    put(px, 8, 13, wood[2])
    hspan(px, 12, 14, 13, wood[2])
    put(px, 15, 13, wood[0])

    hspan(px, 3, 15, 14, wood[0])

    # --- Block 2 (middle block: x=1..13, shifted 2px left) ---
    # Exposed left-hand top surface peeking out beside Block 3
    put(px, 1, 3, wood[0])
    put(px, 2, 3, wood[0])
    for y in (4, 5):
        put(px, 1, y, wood[0])
        put(px, 2, y, cedar[5])
    for y in (6, 7):
        put(px, 1, y, wood[0])
        put(px, 2, y, cedar[4])
    put(px, 1, 8, wood[0])
    put(px, 2, 8, wood[4])

    # Front face of Block 2 (y=9..11)
    put(px, 1, 9, wood[0])
    put(px, 2, 9, cedar[6])
    put(px, 3, 9, cedar[5])
    hspan(px, 4, 8, 9, cedar[4])
    hspan(px, 9, 11, 9, wood[5])
    put(px, 12, 9, wood[4])
    put(px, 13, 9, wood[0])

    put(px, 1, 10, wood[0])
    hspan(px, 2, 4, 10, wood[5])
    hspan(px, 5, 6, 10, wood[4])
    hspan(px, 7, 8, 10, wood[3])
    hspan(px, 9, 10, 10, wood[4])
    hspan(px, 11, 12, 10, wood[3])
    put(px, 13, 10, wood[0])

    hspan(px, 1, 13, 11, wood[0])

    # --- Block 3 (top block: x=3..15, top carved face y=0..6, front y=7..8) ---
    hspan(px, 3, 15, 0, wood[0])
    for y in range(1, 9):
        put(px, 3, y, wood[0])
        put(px, 15, y, wood[0])

    # Raised wooden outer rim framing the carved block face
    for y in (1, 2, 3):
        put(px, 4, y, cedar[6])
        put(px, 14, y, cedar[4])
    for y in (4, 5):
        put(px, 4, y, cedar[5])
        put(px, 14, y, cedar[3])
    hspan(px, 4, 8, 6, cedar[6])
    hspan(px, 9, 12, 6, cedar[5])
    hspan(px, 13, 14, 6, cedar[4])

    # Carved recessed wooden background (x=5..13, y=1..5)
    fill_rect(px, 5, 1, 13, 5, cedar[5])
    put(px, 5, 1, cedar[3])
    put(px, 6, 1, cedar[4])
    put(px, 5, 2, cedar[4])
    put(px, 13, 1, cedar[4])
    put(px, 12, 5, cedar[4])
    put(px, 13, 5, cedar[4])

    # Raised 4-petal flower relief stained with blue dye (centered at x=9, y=3)
    # Top petal
    put(px, 8, 1, blue[3])
    put(px, 9, 1, blue[3])
    put(px, 10, 1, blue[2])
    put(px, 9, 2, blue[3])

    # Left petal
    put(px, 6, 2, blue[3])
    put(px, 7, 2, blue[2])
    put(px, 5, 3, blue[3])
    put(px, 6, 3, blue[4])
    put(px, 7, 3, blue[3])
    put(px, 8, 3, blue[2])
    put(px, 6, 4, blue[2])
    put(px, 7, 4, blue[1])

    # Right petal
    put(px, 11, 2, blue[3])
    put(px, 12, 2, blue[2])
    put(px, 10, 3, blue[2])
    put(px, 11, 3, blue[3])
    put(px, 12, 3, blue[2])
    put(px, 13, 3, blue[1])
    put(px, 11, 4, blue[1])
    put(px, 12, 4, blue[1])

    # Bottom petal
    put(px, 9, 4, blue[2])
    put(px, 8, 5, blue[2])
    put(px, 9, 5, blue[2])
    put(px, 10, 5, blue[1])

    # Bright carved flower center eyelet
    put(px, 9, 3, yellow[5])

    # Front face of Block 3 (y=7..8)
    hspan(px, 4, 5, 7, cedar[4])
    hspan(px, 6, 8, 7, cedar[3])
    put(px, 9, 7, wood[5])
    hspan(px, 10, 12, 7, wood[4])
    hspan(px, 13, 14, 7, wood[3])
    hspan(px, 3, 15, 8, wood[0])

    # -------------------------------------------------------------------------
    # 3. Dye-soaked folded cloth pad beside the stack (right: x=17..30, y=5..14)
    # -------------------------------------------------------------------------
    # y=5: rounded soft cloth top outline
    hspan(px, 18, 28, 5, navy[0])

    # y=6: soft pale-indigo cloth rim + blue dye pool starting
    put(px, 17, 6, navy[0])
    put(px, 18, 6, tile[6])
    put(px, 19, 6, navy[5])
    put(px, 20, 6, blue[3])
    hspan(px, 21, 24, 6, blue[2])
    put(px, 25, 6, blue[3])
    put(px, 26, 6, navy[5])
    put(px, 27, 6, navy[4])
    put(px, 28, 6, navy[3])
    put(px, 29, 6, navy[0])

    # y=7: deep wet indigo dye center with specular wet glint
    put(px, 17, 7, navy[0])
    put(px, 18, 7, navy[5])
    put(px, 19, 7, blue[3])
    put(px, 20, 7, blue[2])
    put(px, 21, 7, blue[1])
    put(px, 22, 7, blue[4])
    put(px, 23, 7, blue[5])
    put(px, 24, 7, blue[1])
    put(px, 25, 7, blue[1])
    put(px, 26, 7, blue[2])
    put(px, 27, 7, blue[3])
    put(px, 28, 7, navy[4])
    put(px, 29, 7, navy[0])

    # y=8: saturated dye center + lower cloth layer corner starting to poke out right
    put(px, 17, 8, navy[0])
    put(px, 18, 8, navy[5])
    put(px, 19, 8, blue[2])
    hspan(px, 20, 21, 8, blue[1])
    put(px, 22, 8, blue[4])
    hspan(px, 23, 25, 8, blue[1])
    put(px, 26, 8, blue[2])
    put(px, 27, 8, blue[3])
    put(px, 28, 8, navy[3])
    put(px, 29, 8, navy[0])
    put(px, 30, 8, navy[0])

    # y=9: rich pooled dye + poking corner ear of under-cloth at x=29
    put(px, 17, 9, navy[0])
    put(px, 18, 9, tile[6])
    put(px, 19, 9, blue[3])
    hspan(px, 20, 21, 9, blue[2])
    hspan(px, 22, 24, 9, blue[1])
    hspan(px, 25, 26, 9, blue[2])
    put(px, 27, 9, navy[4])
    put(px, 28, 9, navy[2])
    put(px, 29, 9, navy[5])
    put(px, 30, 9, navy[0])

    # y=10: plump front upper roll of folded cloth pad with dye soaking over lip
    put(px, 17, 10, navy[0])
    hspan(px, 18, 19, 10, navy[5])
    hspan(px, 20, 21, 10, blue[3])
    hspan(px, 22, 23, 10, blue[2])
    hspan(px, 24, 25, 10, blue[3])
    put(px, 26, 10, navy[5])
    put(px, 27, 10, navy[4])
    put(px, 28, 10, navy[3])
    put(px, 29, 10, navy[4])
    put(px, 30, 10, navy[0])

    # y=11: horizontal cloth fold crease + blue dye wicking through middle
    put(px, 17, 11, navy[0])
    hspan(px, 18, 19, 11, navy[1])
    put(px, 20, 11, blue[2])
    hspan(px, 21, 23, 11, blue[1])
    put(px, 24, 11, blue[2])
    hspan(px, 25, 27, 11, navy[1])
    put(px, 28, 11, navy[2])
    put(px, 29, 11, navy[3])
    put(px, 30, 11, navy[0])

    # y=12: plump lower folded cloth cushion layer
    put(px, 17, 12, navy[0])
    put(px, 18, 12, navy[5])
    put(px, 19, 12, navy[4])
    put(px, 20, 12, blue[3])
    hspan(px, 21, 22, 12, blue[2])
    put(px, 23, 12, blue[3])
    put(px, 24, 12, navy[4])
    put(px, 25, 12, navy[5])
    hspan(px, 26, 27, 12, navy[4])
    put(px, 28, 12, navy[3])
    put(px, 29, 12, navy[2])
    put(px, 30, 12, navy[0])

    # y=13: shaded lower cloth roll underside
    put(px, 18, 13, navy[0])
    put(px, 19, 13, navy[2])
    put(px, 20, 13, navy[3])
    hspan(px, 21, 22, 13, blue[2])
    put(px, 23, 13, navy[3])
    put(px, 24, 13, navy[2])
    put(px, 25, 13, navy[3])
    hspan(px, 26, 27, 13, navy[2])
    put(px, 28, 13, navy[1])
    put(px, 29, 13, navy[0])

    # y=14: bottom indigo cloth outline
    hspan(px, 19, 28, 14, navy[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_caravan_ink_dye_blocks()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-caravan-ink-dye-blocks.png"), "PNG")


if __name__ == "__main__":
    main()