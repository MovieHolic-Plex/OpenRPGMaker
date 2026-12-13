import os
import pathlib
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PALETTE.values() for rgba in ramp}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def draw_brass_tap_handle() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    B = PALETTE["yellow"]   # Brass ramp: B[0] dark bronze outline .. B[5] bright specular shine
    S = PALETTE["steel"]    # Steel ramp: S[0] dark steel outline .. S[6] bright thread/edge highlight
    A = PALETTE["asphalt"]  # Opaque ground contact shadow ramp

    # 1. Soft opaque contact shadow under the hex nut base (biased slightly bottom-right)
    draw.rectangle([10, 13, 22, 13], fill=A[1])
    set_px(img, 21, 13, A[0])

    draw.rectangle([9, 14, 23, 14], fill=A[2])
    draw.rectangle([10, 14, 22, 14], fill=A[1])
    draw.rectangle([11, 14, 21, 14], fill=A[0])

    draw.rectangle([11, 15, 22, 15], fill=A[2])
    draw.rectangle([12, 15, 21, 15], fill=A[1])
    draw.rectangle([13, 15, 19, 15], fill=A[0])

    # 2. 3D Hex Nut at base (y = 10..14, x = 10..21) in 3/4 top-down view
    draw.line([(11, 10), (20, 10)], fill=S[0])
    draw.rectangle([10, 11, 21, 12], fill=S[0])
    draw.rectangle([11, 13, 20, 13], fill=S[0])
    draw.rectangle([12, 14, 19, 14], fill=S[0])

    # Hex nut 3/4 top plane surrounding the spindle base (y = 11)
    set_px(img, 11, 11, S[5])
    set_px(img, 12, 11, S[6])
    set_px(img, 13, 11, S[5])
    set_px(img, 18, 11, S[4])
    set_px(img, 19, 11, S[4])
    set_px(img, 20, 11, S[3])

    # Hex nut three vertical front facets (left lit, center mid, right shaded + vertical corner ridges)
    set_px(img, 11, 12, S[5])
    set_px(img, 12, 12, S[4])
    set_px(img, 12, 13, S[4])

    set_px(img, 13, 12, S[6])  # Crisp left-front vertical hex ridge
    set_px(img, 13, 13, S[5])

    draw.rectangle([14, 12, 16, 12], fill=S[3])
    set_px(img, 17, 12, S[2])
    set_px(img, 14, 13, S[3])
    draw.rectangle([15, 13, 17, 13], fill=S[2])

    set_px(img, 18, 12, S[2])  # Right-front vertical hex ridge
    set_px(img, 18, 13, S[1])

    draw.rectangle([19, 12, 20, 12], fill=S[1])
    set_px(img, 19, 13, S[1])

    # 3. Short vertical threaded spindle (y = 8..11, x = 13..18)
    draw.line([(13, 8), (13, 10)], fill=S[0])
    draw.line([(18, 8), (18, 10)], fill=S[0])

    # Alternating bright screw-thread crests and dark thread grooves
    for y_crest in (8, 10):
        set_px(img, 14, y_crest, S[5])
        set_px(img, 15, y_crest, S[6])
        set_px(img, 16, y_crest, S[4])
        set_px(img, 17, y_crest, S[2])

    set_px(img, 14, 9, S[1])
    set_px(img, 15, 9, S[3])
    set_px(img, 16, 9, S[2])
    set_px(img, 17, 9, S[1])

    # Spindle thread root seating into the center hole of the hex nut
    set_px(img, 14, 11, S[1])
    set_px(img, 15, 11, S[2])
    set_px(img, 16, 11, S[1])
    set_px(img, 17, 11, S[1])

    # 4. Giant Brass Butterfly-Wing Tap Handle (y = 0..7, x = 1..30)
    # Left rounded paddle wing outline & base silhouette (x = 1..12, sweeping upward to outer paddle)
    draw.line([(3, 0), (8, 0)], fill=B[0])
    set_px(img, 2, 1, B[0])
    draw.line([(9, 1), (10, 1)], fill=B[0])
    draw.line([(1, 2), (1, 4)], fill=B[0])
    draw.line([(11, 2), (12, 2)], fill=B[0])
    draw.line([(2, 5), (4, 5)], fill=B[0])
    draw.line([(5, 6), (12, 6)], fill=B[0])

    # Left wing flat 3/4 top metallic plane (y = 1..3)
    draw.rectangle([3, 1, 8, 2], fill=B[4])
    draw.rectangle([9, 2, 10, 2], fill=B[3])
    set_px(img, 2, 2, B[5])
    set_px(img, 3, 1, B[5])
    set_px(img, 6, 1, B[3])
    set_px(img, 5, 2, B[3])

    # Left wing front bevel lip (sharp transition between flat top face and vertical front edge)
    set_px(img, 2, 3, B[4])
    draw.line([(3, 2), (4, 2)], fill=B[4])
    draw.line([(5, 3), (11, 3)], fill=B[4])
    set_px(img, 8, 3, B[3])
    set_px(img, 12, 3, B[3])

    # Left wing crisp diagonal metallic specular shine band across flat top surface
    for sx, sy in ((5, 3), (6, 3), (6, 2), (7, 2), (7, 1), (8, 1)):
        set_px(img, sx, sy, B[5])

    # Left wing 2px-thick vertical front slab edge (shaded for thickness & volume)
    set_px(img, 2, 4, B[2])
    set_px(img, 3, 3, B[3])
    set_px(img, 3, 4, B[1])
    set_px(img, 4, 3, B[2])
    set_px(img, 4, 4, B[1])
    draw.line([(5, 4), (12, 4)], fill=B[2])
    set_px(img, 6, 4, B[3])  # Specular reflection continuing onto front bevel
    draw.line([(5, 5), (12, 5)], fill=B[1])

    # Right rounded paddle wing outline & base silhouette (x = 19..30, sweeping upward symmetrically)
    draw.line([(23, 0), (28, 0)], fill=B[0])
    draw.line([(21, 1), (22, 1)], fill=B[0])
    set_px(img, 29, 1, B[0])
    draw.line([(19, 2), (20, 2)], fill=B[0])
    draw.line([(30, 2), (30, 4)], fill=B[0])
    draw.line([(27, 5), (29, 5)], fill=B[0])
    draw.line([(19, 6), (26, 6)], fill=B[0])

    # Right wing flat 3/4 top metallic plane (slightly warmer base tone away from top-left light)
    draw.rectangle([23, 1, 28, 2], fill=B[3])
    set_px(img, 23, 1, B[4])
    set_px(img, 26, 2, B[4])
    set_px(img, 27, 1, B[4])
    draw.line([(21, 2), (22, 2)], fill=B[3])
    set_px(img, 29, 2, B[3])

    # Right wing front bevel lip
    set_px(img, 19, 3, B[2])
    set_px(img, 20, 3, B[3])
    set_px(img, 21, 3, B[4])
    set_px(img, 22, 3, B[3])
    set_px(img, 25, 3, B[4])
    set_px(img, 26, 3, B[3])
    set_px(img, 29, 3, B[2])

    # Right wing parallel diagonal metallic specular shine band across flat top surface
    for sx, sy in ((23, 3), (24, 3), (24, 2), (25, 2), (25, 1), (26, 1)):
        set_px(img, sx, sy, B[5])

    # Right wing 2px-thick vertical front slab edge (shaded darker toward far right)
    draw.line([(19, 4), (26, 4)], fill=B[2])
    set_px(img, 24, 4, B[3])
    set_px(img, 19, 5, B[0])
    draw.line([(20, 5), (26, 5)], fill=B[1])
    set_px(img, 27, 3, B[2])
    set_px(img, 27, 4, B[1])
    set_px(img, 28, 3, B[1])
    set_px(img, 28, 4, B[1])
    set_px(img, 29, 4, B[1])

    # 5. Central Polished Brass Cap (y = 1..4, x = 13..18) & Square Brass Socket Collar (y = 5..7, x = 12..19)
    draw.line([(14, 1), (17, 1)], fill=B[0])
    set_px(img, 13, 2, B[0])
    set_px(img, 18, 2, B[0])

    # Polished cap oval top plane
    set_px(img, 14, 2, B[5])
    set_px(img, 15, 2, B[5])
    set_px(img, 16, 2, B[4])
    set_px(img, 17, 2, B[3])

    set_px(img, 13, 3, B[1])  # Left cap separation crease
    set_px(img, 14, 3, B[5])
    set_px(img, 15, 3, B[4])
    set_px(img, 16, 3, B[4])
    set_px(img, 17, 3, B[3])
    set_px(img, 18, 3, B[1])  # Right cap separation crease

    # Cylindrical cap front rim
    set_px(img, 13, 4, B[1])
    set_px(img, 14, 4, B[4])
    set_px(img, 15, 4, B[3])
    set_px(img, 16, 4, B[2])
    set_px(img, 17, 4, B[1])
    set_px(img, 18, 4, B[0])

    # Square brass socket collar underneath the central cap, overhanging the threaded spindle
    set_px(img, 13, 5, B[4])  # Lit left face of square socket
    set_px(img, 14, 5, B[3])
    set_px(img, 15, 5, B[3])
    set_px(img, 16, 5, B[4])  # Crisp vertical 90-degree front corner ridge of square socket
    set_px(img, 17, 5, B[1])  # Shaded right face of square socket
    set_px(img, 18, 5, B[1])

    set_px(img, 13, 6, B[3])
    set_px(img, 14, 6, B[2])
    set_px(img, 15, 6, B[2])
    set_px(img, 16, 6, B[3])  # Corner ridge continues down socket block
    set_px(img, 17, 6, B[1])
    set_px(img, 18, 6, B[1])

    draw.line([(13, 7), (18, 7)], fill=B[0])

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
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-giants-brass-tap-handle"
    sprite = draw_brass_tap_handle()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()