import os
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PALETTE.values()
    for rgba in colors
}


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_hooded_duffel() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W0, W1, W2, W3, W4, W5, W6 = PALETTE["wood"]
    G0, G1, G2, G3, G4, G5, _ = PALETTE["foliage"]
    R0, R1, R2, R3, R4, R5 = PALETTE["straw"]
    SH_CORE = PALETTE["ink"][0]
    SH_SOFT = PALETTE["pavement"][0]

    # 1. Ground contact shadow (shifted slightly bottom-right for top-left light)
    draw.rectangle([4, 15, 28, 15], fill=SH_SOFT)
    draw.rectangle([6, 15, 26, 15], fill=SH_CORE)
    draw.point([(29, 14)], fill=SH_SOFT)

    # 2. Long brown/ochre canvas duffel bag body (3/4 cylindrical capsule)
    draw.rectangle([3, 5, 28, 14], fill=W0)
    draw.rectangle([2, 6, 29, 13], fill=W0)
    draw.rectangle([1, 7, 30, 12], fill=W0)

    # Rope cinch indentations at bottom outline so rounded ends & middle bulge out
    draw.point([(10, 14), (21, 14)], fill=SH_SOFT)
    draw.point([(11, 14), (22, 14)], fill=SH_CORE)

    # Duffel top plane (y=6..7) - clearly lit 3/4 upper surface
    draw.line([(3, 6), (28, 6)], fill=W5)
    draw.line([(4, 6), (6, 6)], fill=W6)
    draw.point([(26, 6)], fill=W6)

    draw.line([(2, 7), (26, 7)], fill=W5)
    draw.line([(27, 7), (29, 7)], fill=W4)
    draw.point([(5, 7)], fill=W6)

    # Duffel front face cylindrical shading (y=8..13)
    draw.line([(2, 8), (27, 8)], fill=W4)
    draw.point([(2, 8), (5, 8)], fill=W5)
    draw.line([(28, 8), (29, 8)], fill=W3)

    draw.line([(2, 9), (8, 9)], fill=W4)
    draw.line([(9, 9), (10, 9)], fill=W3)
    draw.point([(13, 9)], fill=W3)
    draw.line([(14, 9), (18, 9)], fill=W4)
    draw.line([(19, 9), (20, 9)], fill=W3)
    draw.point([(21, 9)], fill=W2)
    draw.point([(24, 9)], fill=W3)
    draw.point([(25, 9)], fill=W4)
    draw.line([(26, 9), (27, 9)], fill=W3)
    draw.line([(28, 9), (29, 9)], fill=W2)

    # Stitched canvas welt & tension folds across mid-front (y=10)
    draw.point([(2, 10)], fill=W4)
    draw.point([(3, 10)], fill=W3)
    draw.point([(5, 10), (8, 10)], fill=W4)
    draw.line([(6, 10), (7, 10)], fill=W5)
    draw.point([(9, 10)], fill=W3)
    draw.point([(10, 10)], fill=W2)
    draw.point([(13, 10)], fill=W3)
    draw.point([(14, 10), (18, 10)], fill=W4)
    draw.line([(15, 10), (17, 10)], fill=W5)
    draw.line([(19, 10), (20, 10)], fill=W3)
    draw.point([(21, 10)], fill=W2)
    draw.point([(24, 10)], fill=W3)
    draw.point([(25, 10)], fill=W4)
    draw.line([(26, 10), (27, 10)], fill=W3)
    draw.line([(28, 10), (29, 10)], fill=W2)

    # Lower front cylinder curvature (y=11..13)
    draw.line([(2, 11), (8, 11)], fill=W3)
    draw.point([(9, 11)], fill=W2)
    draw.point([(10, 11)], fill=W1)
    draw.point([(13, 11)], fill=W2)
    draw.line([(14, 11), (19, 11)], fill=W3)
    draw.point([(20, 11)], fill=W2)
    draw.point([(21, 11)], fill=W1)
    draw.point([(24, 11)], fill=W2)
    draw.line([(25, 11), (26, 11)], fill=W3)
    draw.line([(27, 11), (28, 11)], fill=W2)
    draw.point([(29, 11)], fill=W1)

    draw.line([(2, 12), (8, 12)], fill=W2)
    draw.point([(9, 12), (12, 12)], fill=W1)
    draw.line([(13, 12), (19, 12)], fill=W2)
    draw.point([(20, 12), (23, 12)], fill=W1)
    draw.line([(24, 12), (27, 12)], fill=W2)
    draw.line([(28, 12), (29, 12)], fill=W1)

    draw.line([(4, 13), (9, 13)], fill=W1)
    draw.line([(12, 13), (20, 13)], fill=W1)
    draw.line([(23, 13), (28, 13)], fill=W1)

    # Left 3/4 oval duffel end-cap stitched seam
    draw.point([(3, 6), (3, 13)], fill=W2)
    draw.line([(4, 7), (4, 12)], fill=W2)

    # 3. Folded green cloak strapped flat on top + empty pointed hood
    # Folded cloak pad base silhouette (y=4..8)
    draw.rectangle([9, 4, 23, 4], fill=G0)
    draw.rectangle([8, 5, 24, 6], fill=G0)
    draw.rectangle([9, 7, 25, 7], fill=G0)
    draw.rectangle([10, 8, 24, 8], fill=G0)

    # Cloak top plane & layered cloth edge shading
    draw.point([(9, 5)], fill=G5)
    draw.line([(12, 5), (14, 5)], fill=G4)
    draw.point([(15, 5), (17, 5)], fill=G2)
    draw.point([(16, 5)], fill=G1)
    draw.line([(18, 5), (19, 5)], fill=G4)
    draw.point([(20, 5), (23, 5)], fill=G3)

    draw.point([(9, 6)], fill=G4)
    draw.line([(12, 6), (13, 6)], fill=G5)
    draw.line([(14, 6), (17, 6)], fill=G4)
    draw.line([(18, 6), (20, 6)], fill=G3)
    draw.point([(23, 6)], fill=G2)

    draw.point([(10, 7)], fill=G3)
    draw.point([(13, 7)], fill=G2)
    draw.point([(14, 7), (20, 7)], fill=G1)
    draw.line([(15, 7), (17, 7)], fill=G3)
    draw.line([(18, 7), (19, 7)], fill=G2)
    draw.point([(21, 7), (24, 7)], fill=G2)

    # Empty pointed hood rising above top outline (y=0..4, x=12..21)
    draw.line([(15, 0), (18, 0)], fill=G0)
    draw.line([(14, 1), (20, 1)], fill=G0)
    draw.line([(13, 2), (21, 2)], fill=G0)
    draw.line([(12, 3), (20, 3)], fill=G0)

    # Lit conical hood surface & tapered pointed tail
    draw.point([(15, 1), (16, 1)], fill=G5)
    draw.point([(17, 1)], fill=G4)
    draw.point([(18, 1)], fill=G3)

    draw.point([(17, 2)], fill=G4)
    draw.point([(18, 2)], fill=G3)
    draw.line([(19, 2), (20, 2)], fill=G2)

    draw.point([(17, 3)], fill=G3)
    draw.point([(18, 3)], fill=G2)
    draw.point([(19, 4)], fill=G4)

    # Open cowl rim & recessed dark hollow interior of the empty hood
    draw.point([(14, 2), (13, 3)], fill=G5)
    draw.point([(13, 4), (14, 4)], fill=G4)
    draw.point([(15, 2), (14, 3), (15, 3), (15, 4)], fill=G0)
    draw.point([(16, 2), (16, 3), (16, 4)], fill=G1)
    draw.point([(17, 4)], fill=G2)

    # 4. Two curved hemp rope bands cinching both cloak and duffel bag
    # Left rope band (curves 1px forward across cylinder equator)
    left_rope = [
        (10, 4, R0), (11, 4, R0),
        (10, 5, R5), (11, 5, R4),
        (10, 6, R4), (11, 6, R3),
        (11, 7, R5), (12, 7, R3),
        (11, 8, R4), (12, 8, R2),
        (11, 9, R3), (12, 9, R2),
        (11, 10, R4), (12, 10, R2),
        (11, 11, R3), (12, 11, R1),
        (10, 12, R2), (11, 12, R1),
        (10, 13, R0), (11, 13, R0),
    ]
    for rx, ry, col in left_rope:
        draw.point((rx, ry), fill=col)

    # Right rope band (parallel 3/4 elliptical wrap, shaded slightly darker)
    right_rope = [
        (21, 4, R0), (22, 4, R0),
        (21, 5, R4), (22, 5, R3),
        (21, 6, R3), (22, 6, R2),
        (22, 7, R4), (23, 7, R2),
        (22, 8, R3), (23, 8, R1),
        (22, 9, R2), (23, 9, R1),
        (22, 10, R3), (23, 10, R1),
        (22, 11, R2), (23, 11, R1),
        (21, 12, R2), (22, 12, R1),
        (21, 13, R0), (22, 13, R0),
    ]
    for rx, ry, col in right_rope:
        draw.point((rx, ry), fill=col)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_hooded_duffel()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-camp-hooded-duffel.png"), format="PNG")


if __name__ == "__main__":
    main()