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


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def build_allowed_rgb() -> set[tuple[int, int, int]]:
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed.add(rgba[:3])
    return allowed


def draw_runestone() -> Image.Image:
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def px(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        img.putpixel((x, y), color)

    def hspan(x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        draw.line([(x0, y), (x1, y)], fill=color)

    # --- 1. Main 3D Stone Prism Body (y = 3..25, x = 2..13) ---
    # Outer vertical stone outlines
    draw.rectangle([2, 2, 13, 25], fill=c("concrete", 2))
    draw.line([(2, 2), (2, 24)], fill=c("pavement", 0))
    draw.line([(13, 3), (13, 24)], fill=c("pavement", 0))

    # Lit left chamfered vertical face (x = 3)
    draw.line([(3, 9), (3, 15)], fill=c("concrete", 4))
    px(3, 16, c("concrete", 2))  # weathered horizontal chink
    draw.line([(3, 17), (3, 21)], fill=c("concrete", 3))
    px(3, 22, c("concrete", 2))

    # Front rune-bearing vertical face base shading (x = 4..10, y = 10..24)
    draw.rectangle([4, 10, 10, 24], fill=c("concrete", 2))
    hspan(4, 6, 10, c("concrete", 3))
    draw.rectangle([4, 11, 5, 14], fill=c("concrete", 3))
    px(4, 17, c("concrete", 3))
    px(4, 19, c("concrete", 1))
    draw.rectangle([9, 19, 10, 24], fill=c("concrete", 1))

    # Shaded right vertical side face (x = 11..12, y = 8..24)
    draw.line([(11, 9), (11, 20)], fill=c("concrete", 1))
    draw.line([(11, 21), (11, 23)], fill=c("pavement", 1))
    draw.line([(12, 8), (12, 18)], fill=c("pavement", 1))
    draw.line([(12, 19), (12, 23)], fill=c("concrete", 0))
    # Subtle weathered diagonal crack on right side face
    px(11, 14, c("concrete", 0))
    px(12, 15, c("concrete", 0))

    # --- 2. Clearly Visible 3/4 Top Plane / Crown (y = 1..9, 7 interior rows deep) ---
    # Row 1: flat north rim outline
    hspan(3, 11, 1, c("pavement", 0))

    # Row 2: back row of bright top plane + tiny weathered corner moss speck
    px(2, 2, c("pavement", 0))
    hspan(3, 6, 2, c("concrete", 6))
    hspan(7, 9, 2, c("concrete", 5))
    px(10, 2, c("moss", 3))
    px(11, 2, c("moss", 2))
    px(12, 2, c("moss", 0))
    px(13, 2, (0, 0, 0, 0))

    # Rows 3..6: broad sunlit horizontal top surface
    hspan(3, 6, 3, c("concrete", 6))
    hspan(7, 8, 3, c("concrete", 5))
    px(9, 3, c("concrete", 4))
    hspan(10, 11, 3, c("concrete", 5))
    px(12, 3, c("concrete", 4))

    hspan(3, 5, 4, c("concrete", 6))
    hspan(6, 9, 4, c("concrete", 5))
    px(10, 4, c("concrete", 3))  # subtle weathered pit on top slab
    hspan(11, 12, 4, c("concrete", 4))

    hspan(3, 4, 5, c("concrete", 6))
    hspan(5, 9, 5, c("concrete", 5))
    hspan(10, 12, 5, c("concrete", 4))

    hspan(3, 8, 6, c("concrete", 5))
    hspan(9, 12, 6, c("concrete", 4))

    # Row 7: narrowing front rim step 1 (SE bevel starts narrowing)
    hspan(3, 10, 7, c("concrete", 5))
    px(11, 7, c("concrete", 4))
    px(12, 7, c("concrete", 0))

    # Row 8: narrowing front rim step 2 (SW & SE bevels frame bright sunlit south lip)
    px(3, 8, c("concrete", 0))
    hspan(4, 7, 8, c("concrete", 6))
    hspan(8, 10, 8, c("concrete", 5))
    px(11, 8, c("concrete", 0))

    # Row 9: distinct high-contrast dark south-edge line separating top plane from rune face
    hspan(4, 6, 9, c("concrete", 0))
    hspan(7, 10, 9, c("pavement", 0))

    # --- 3. Carved Glowing Cyan Runes on Front Face (y = 11..23, centered at x = 7) ---
    # Row 11: upper diamond apex
    px(6, 11, c("glass", 3))
    px(7, 11, c("glass", 6))
    px(8, 11, c("glass", 3))

    # Row 12: upper diamond diagonals with dark carved inner socket
    px(5, 12, c("glass", 2))
    px(6, 12, c("glass", 6))
    px(7, 12, c("glass", 2))
    px(8, 12, c("glass", 5))
    px(9, 12, c("glass", 2))

    # Row 13: outer diamond corners + luminous core spark
    px(4, 13, c("glass", 2))
    px(5, 13, c("teal", 5))
    px(6, 13, c("teal", 1))
    px(7, 13, c("coolwhite", 5))
    px(8, 13, c("teal", 1))
    px(9, 13, c("glass", 5))
    px(10, 13, c("glass", 2))

    # Row 14: lower diamond diagonals
    px(5, 14, c("glass", 2))
    px(6, 14, c("glass", 6))
    px(7, 14, c("glass", 2))
    px(8, 14, c("glass", 5))
    px(9, 14, c("glass", 2))

    # Row 15: diamond bottom nexus
    px(6, 15, c("glass", 3))
    px(7, 15, c("coolwhite", 5))
    px(8, 15, c("glass", 3))

    # Row 16: upper-left elder rune branch + central stem
    px(4, 16, c("glass", 2))
    px(5, 16, c("teal", 4))
    px(6, 16, c("teal", 1))
    px(7, 16, c("glass", 6))
    px(8, 16, c("glass", 2))

    # Row 17: diagonal runic crossbar
    px(5, 17, c("glass", 2))
    px(6, 17, c("glass", 5))
    px(7, 17, c("coolwhite", 5))
    px(8, 17, c("glass", 5))
    px(9, 17, c("glass", 2))

    # Row 18: central stem + lower-right elder rune branch
    px(6, 18, c("glass", 2))
    px(7, 18, c("glass", 6))
    px(8, 18, c("teal", 1))
    px(9, 18, c("teal", 4))
    px(10, 18, c("glass", 2))

    # Row 19: lower staff node
    px(6, 19, c("glass", 3))
    px(7, 19, c("glass", 6))
    px(8, 19, c("glass", 3))

    # Row 20: forked rune base shoulders
    px(5, 20, c("glass", 2))
    px(6, 20, c("glass", 5))
    px(7, 20, c("coolwhite", 5))
    px(8, 20, c("glass", 5))
    px(9, 20, c("glass", 2))

    # Row 21: forked rune legs with carved negative-space channels
    px(4, 21, c("glass", 2))
    px(5, 21, c("teal", 4))
    px(6, 21, c("teal", 1))
    px(7, 21, c("glass", 5))
    px(8, 21, c("teal", 1))
    px(9, 21, c("glass", 4))
    px(10, 21, c("glass", 1))

    # Row 22: bottom rune tip
    px(6, 22, c("glass", 2))
    px(7, 22, c("teal", 4))
    px(8, 22, c("glass", 2))

    # --- 4. Weathered Mossy Base (y = 23..29, x = 1..14) + Contact Shadow (y = 28..30) ---
    # Row 23: moss cushions climbing left and right lower corners
    px(2, 23, c("moss", 0))
    px(3, 23, c("moss", 4))
    px(4, 23, c("moss", 3))
    px(5, 23, c("moss", 0))
    px(6, 23, c("concrete", 2))
    px(7, 23, c("teal", 2))  # subtle cyan ambient glow below rune tip
    px(8, 23, c("concrete", 2))
    px(9, 23, c("concrete", 1))
    px(10, 23, c("moss", 0))
    px(11, 23, c("moss", 3))
    px(12, 23, c("moss", 1))
    px(13, 23, c("moss", 0))

    # Row 24: sunlit left moss crest and shaded right moss cushion
    px(2, 24, c("moss", 0))
    px(3, 24, c("moss", 5))
    px(4, 24, c("moss", 4))
    px(5, 24, c("moss", 3))
    px(6, 24, c("moss", 0))
    px(7, 24, c("concrete", 1))
    px(8, 24, c("concrete", 1))
    px(9, 24, c("moss", 0))
    px(10, 24, c("moss", 4))
    px(11, 24, c("moss", 3))
    px(12, 24, c("moss", 2))
    px(13, 24, c("moss", 0))

    # Row 25: base moss cushions bulge out to x = 1..14
    px(1, 25, c("moss", 0))
    hspan(2, 3, 25, c("moss", 4))
    px(4, 25, c("moss", 3))
    px(5, 25, c("moss", 2))
    px(6, 25, c("moss", 3))
    px(7, 25, c("moss", 0))
    hspan(8, 9, 25, c("moss", 3))
    hspan(10, 11, 25, c("moss", 2))
    hspan(12, 13, 25, c("moss", 1))
    px(14, 25, c("moss", 0))

    # Row 26: thick 3D moss tufts across lower base
    px(1, 26, c("moss", 0))
    hspan(2, 3, 26, c("moss", 3))
    px(4, 26, c("moss", 2))
    px(5, 26, c("moss", 1))
    px(6, 26, c("moss", 4))
    px(7, 26, c("moss", 3))
    hspan(8, 9, 26, c("moss", 2))
    px(10, 26, c("moss", 1))
    px(11, 26, c("moss", 2))
    hspan(12, 13, 26, c("moss", 1))
    px(14, 26, c("moss", 0))

    # Row 27: mossy stone foundation with weathered stone peeking through
    px(1, 27, c("moss", 0))
    px(2, 27, c("moss", 2))
    px(3, 27, c("moss", 1))
    px(4, 27, c("moss", 2))
    px(5, 27, c("pavement", 1))
    px(6, 27, c("concrete", 2))
    px(7, 27, c("moss", 2))
    px(8, 27, c("moss", 1))
    px(9, 27, c("pavement", 1))
    hspan(10, 12, 27, c("moss", 1))
    hspan(13, 14, 27, c("moss", 0))

    # Row 28: lower base rim + side contact shadow start
    px(1, 28, c("asphalt", 1))
    px(2, 28, c("moss", 0))
    px(3, 28, c("moss", 1))
    px(4, 28, c("moss", 0))
    px(5, 28, c("pavement", 0))
    px(6, 28, c("pavement", 1))
    px(7, 28, c("moss", 1))
    px(8, 28, c("moss", 0))
    px(9, 28, c("pavement", 0))
    px(10, 28, c("moss", 1))
    hspan(11, 13, 28, c("moss", 0))
    px(14, 28, c("asphalt", 0))

    # Row 29: grounded bottom outline + inner shadow
    px(2, 29, c("asphalt", 1))
    hspan(3, 4, 29, c("moss", 0))
    hspan(5, 6, 29, c("pavement", 0))
    hspan(7, 8, 29, c("moss", 0))
    px(9, 29, c("pavement", 0))
    hspan(10, 11, 29, c("moss", 0))
    hspan(12, 13, 29, c("asphalt", 0))
    px(14, 29, c("asphalt", 1))

    # Row 30: soft opaque contact shadow weighted slightly down-right
    hspan(3, 4, 30, c("asphalt", 1))
    hspan(5, 12, 30, c("asphalt", 0))
    hspan(13, 14, 30, c("asphalt", 1))

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], allowed_rgb: set[tuple[int, int, int]]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite = draw_runestone()
    validate_sprite(sprite, (16, 32), allowed_rgb)

    out_path = os.path.join(out_dir, "fa-runestone.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()