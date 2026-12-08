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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


PALETTE_RGB = {
    ramp: [hex_to_rgb(c) for c in shades]
    for ramp, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {rgb for shades in PALETTE_RGB.values() for rgb in shades}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = PALETTE_RGB[ramp][idx]
    return (r, g, b, 255)


def put_pixels(img: Image.Image, coords: list[tuple[int, int]], rgba: tuple[int, int, int, int]) -> None:
    for x, y in coords:
        if 0 <= x < img.width and 0 <= y < img.height:
            img.putpixel((x, y), rgba)


def draw_fa_violet_geode() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the boulder (cast slightly down-right)
    shadow_outer = [
        (4, 24), (6, 27), (10, 29), (18, 29), (25, 28),
        (28, 25), (30, 21), (29, 18), (26, 22),
    ]
    shadow_inner = [
        (5, 25), (8, 28), (17, 28), (24, 27), (27, 24), (29, 20), (26, 21),
    ]
    draw.polygon(shadow_outer, fill=col("asphalt", 1), outline=col("asphalt", 1))
    draw.polygon(shadow_inner, fill=col("kuro", 0), outline=col("kuro", 0))

    # 2. Asymmetric rough grey/charcoal boulder lying flat on its side/back
    # Left shoulder sits higher and chunkier; right end tapers lower and wider.
    boulder_outline = [
        (8, 2), (15, 2), (20, 4), (25, 7), (28, 10),
        (29, 14), (29, 19), (27, 23), (23, 26), (16, 27),
        (9, 27), (5, 25), (3, 21), (2, 16), (2, 10), (5, 5),
    ]
    draw.polygon(boulder_outline, fill=col("steel", 2), outline=col("steel", 0))

    # 3. 3D Boulder facets and rocky planes (top-left light source)
    # Lit upper-left shoulder and left cheek facet
    lit_left_shoulder = [
        (6, 5), (8, 3), (15, 3), (18, 5),
        (14, 18), (7, 20), (3, 16), (3, 10),
    ]
    draw.polygon(lit_left_shoulder, fill=col("steel", 3))

    # Brightest sunlit top-left rock ridge and facet ledges
    bright_top_ridge = [
        (5, 6), (8, 3), (13, 3), (10, 5), (4, 11), (3, 10),
    ]
    draw.polygon(bright_top_ridge, fill=col("steel", 4))
    draw.polygon([(3, 13), (4, 12), (6, 15), (4, 16)], fill=col("steel", 4))
    put_pixels(img, [(8, 3), (9, 3), (3, 11), (4, 14)], col("steel", 5))

    # Mid-lit front-left cliff step beneath the geode fracture
    draw.polygon(
        [(7, 16), (14, 17), (14, 20), (8, 20)],
        fill=col("steel", 3),
    )
    draw.line([(8, 21), (13, 21)], fill=col("steel", 3))

    # Shaded right slope and lower-front rock mass
    shaded_right_flank = [
        (15, 17), (24, 12), (28, 11), (28, 19),
        (26, 22), (22, 25), (15, 26), (14, 21),
    ]
    draw.polygon(shaded_right_flank, fill=col("steel", 1))

    # Shaded lower-left undercut near ground
    shaded_left_base = [
        (4, 20), (8, 22), (14, 24), (14, 26), (9, 26), (6, 24),
    ]
    draw.polygon(shaded_left_base, fill=col("steel", 1))

    # Deepest bottom-right boulder underside overhang
    deep_underside = [
        (11, 26), (17, 24), (24, 22), (27, 19),
        (26, 22), (22, 25), (16, 26),
    ]
    draw.polygon(deep_underside, fill=col("flagstone", 0))

    # Rocky cleavage cracks & angular facet ridges on the front boulder face
    # Primary vertical-diagonal fracture descending from the front geode V-notch
    draw.line([(15, 18), (15, 20), (14, 23), (14, 26)], fill=col("steel", 0))
    put_pixels(img, [(13, 19), (13, 20), (13, 22)], col("steel", 3))
    put_pixels(img, [(16, 19), (16, 21), (15, 24)], col("flagstone", 0))

    # Secondary crag cracks on left cheek and right slope
    draw.line([(3, 17), (6, 18), (8, 21)], fill=col("steel", 1))
    put_pixels(img, [(6, 18), (7, 19)], col("steel", 0))
    put_pixels(img, [(7, 17), (8, 17)], col("steel", 4))

    draw.line([(21, 17), (24, 18), (27, 17)], fill=col("steel", 0))
    put_pixels(img, [(21, 16), (22, 16), (23, 17)], col("steel", 2))
    put_pixels(img, [(26, 12), (27, 13), (26, 14)], col("steel", 2))

    # Re-assert clean 1px dark rock ramp outline around exterior silhouette
    draw.line(boulder_outline + [boulder_outline[0]], fill=col("steel", 0))

    # 4. Thick white mineral rim around ONE asymmetric cracked-open top hollow
    rim_outer_seam = [
        (7, 5), (9, 4), (16, 4), (21, 6), (24, 8),
        (25, 11), (24, 14), (20, 16), (17, 18), (15, 18),
        (12, 16), (7, 16), (4, 13), (4, 9), (5, 7),
    ]
    draw.polygon(rim_outer_seam, fill=col("white", 0), outline=col("white", 0))

    # Thick 2-3px bright quartz/mineral band inset 1px inside the mineral seam
    rim_bright_body = [
        (7, 6), (9, 5), (16, 5), (20, 7), (23, 9),
        (24, 11), (23, 13), (20, 15), (17, 17), (15, 17),
        (12, 15), (7, 15), (5, 13), (5, 9), (6, 7),
    ]
    draw.polygon(rim_bright_body, fill=col("white", 4), outline=col("white", 4))

    #Directional shading across the thick white mineral rim:
    # Inner translucent agate/chalcedony sub-band sloping down into the crystal base
    draw.line([(7, 6), (16, 6), (20, 8), (22, 9)], fill=col("white", 2))
    draw.line([(6, 8), (6, 12)], fill=col("white", 3))

    # Right & lower-right shaded quartz rim facets
    put_pixels(
        img,
        [
            (23, 9), (24, 10), (24, 11), (24, 12), (23, 13),
            (21, 14), (22, 14), (19, 15), (20, 15), (17, 17), (16, 17),
        ],
        col("white", 3),
    )
    put_pixels(img, [(24, 12), (23, 13), (20, 15), (17, 17)], col("white", 1))

    # Inner-right wall catchlight facing top-left light across the basin
    put_pixels(img, [(23, 10), (23, 11), (22, 13)], col("white", 5))

    # Sunlit top-left ridge & front-left broken mineral lip
    draw.line([(8, 5), (15, 5)], fill=col("white", 5))
    draw.line([(5, 8), (5, 13), (7, 14), (12, 14), (15, 16)], fill=col("white", 5))
    draw.line([(7, 15), (11, 15)], fill=col("white", 5))
    put_pixels(
        img,
        [
            (9, 5), (10, 5), (11, 5),
            (5, 9), (5, 10), (5, 11),
            (7, 14), (8, 14), (9, 14), (10, 14), (13, 15), (14, 15),
        ],
        col("white", 6),
    )

    # 5. Jagged hollow interior lined with inward-pointing violet crystals
    hollow_poly = [
        (8, 7), (16, 7), (19, 8), (22, 10),
        (22, 12), (19, 13), (17, 14), (13, 14),
        (11, 13), (8, 13), (7, 12), (7, 9),
    ]
    draw.polygon(hollow_poly, fill=col("ink", 1), outline=col("ink", 1))

    # Deep central void (ink[0] = darkest violet ramp shade) so crystal points read sharply
    void_poly = [
        (9, 9), (18, 9), (20, 11), (18, 13), (12, 13), (8, 12),
    ]
    draw.polygon(void_poly, fill=col("ink", 0), outline=col("ink", 0))
    put_pixels(
        img,
        [(11, 7), (11, 8), (16, 7), (16, 8), (7, 12), (12, 13), (12, 14), (16, 14)],
        col("ink", 0),
    )

    # Crystal 1: Left wall prism pointing inward-right to (10, 10)
    put_pixels(img, [(7, 11)], col("ink", 2))
    put_pixels(img, [(8, 11), (9, 11)], col("rooftile", 1))
    put_pixels(img, [(7, 10)], col("pink", 1))
    put_pixels(img, [(7, 9), (8, 10)], col("pink", 2))
    put_pixels(img, [(8, 9)], col("pink", 3))
    put_pixels(img, [(10, 10)], col("navy", 5))
    put_pixels(img, [(9, 10)], col("white", 6))

    # Crystal 2: Top-left tooth pointing down-right to (11, 9)
    put_pixels(img, [(10, 7)], col("rooftile", 1))
    put_pixels(img, [(11, 8)], col("ink", 2))
    put_pixels(img, [(8, 7)], col("pink", 1))
    put_pixels(img, [(9, 7)], col("pink", 2))
    put_pixels(img, [(10, 8)], col("navy", 5))
    put_pixels(img, [(9, 8), (11, 9)], col("pink", 3))

    # Crystal 3: Large top-center amethyst prism pointing down into void at (14, 10)
    put_pixels(img, [(15, 7), (15, 9)], col("ink", 2))
    put_pixels(img, [(15, 8)], col("rooftile", 1))
    put_pixels(img, [(14, 7), (14, 8)], col("navy", 4))
    put_pixels(img, [(12, 7), (14, 9)], col("pink", 1))
    put_pixels(img, [(13, 7), (12, 8)], col("pink", 2))
    put_pixels(img, [(13, 8), (14, 10)], col("pink", 3))
    put_pixels(img, [(13, 9)], col("white", 6))

    # Crystal 4: Top-right angled spike pointing down-left to (17, 10)
    put_pixels(img, [(19, 8), (19, 9)], col("ink", 2))
    put_pixels(img, [(18, 9)], col("rooftile", 1))
    put_pixels(img, [(18, 8)], col("pink", 2))
    put_pixels(img, [(17, 8)], col("navy", 5))
    put_pixels(img, [(17, 9)], col("pink", 3))
    put_pixels(img, [(17, 10)], col("pink", 4))

    # Crystal 5: Right corner prism pointing inward-left to (19, 11)
    put_pixels(img, [(21, 12), (22, 12)], col("ink", 2))
    put_pixels(img, [(22, 11)], col("rooftile", 1))
    put_pixels(img, [(20, 9), (22, 10), (20, 11)], col("pink", 1))
    put_pixels(img, [(21, 10), (21, 11)], col("pink", 2))
    put_pixels(img, [(20, 10)], col("navy", 5))
    put_pixels(img, [(19, 11)], col("white", 6))

    # Crystal 6: Bottom-left front-wall tooth pointing up-right to (11, 11)
    put_pixels(img, [(11, 13)], col("ink", 2))
    put_pixels(img, [(9, 13), (11, 12)], col("rooftile", 1))
    put_pixels(img, [(10, 13)], col("pink", 1))
    put_pixels(img, [(9, 12)], col("pink", 2))
    put_pixels(img, [(10, 12)], col("navy", 5))
    put_pixels(img, [(11, 11)], col("pink", 3))

    # Crystal 7: Bottom-center notch tooth pointing up to (14, 12)
    put_pixels(img, [(15, 14), (15, 13)], col("ink", 2))
    put_pixels(img, [(13, 14)], col("rooftile", 1))
    put_pixels(img, [(14, 14), (14, 13)], col("pink", 1))
    put_pixels(img, [(13, 13)], col("pink", 2))
    put_pixels(img, [(14, 12)], col("navy", 5))

    # Crystal 8: Bottom-right front-wall tooth pointing up-left to (17, 12)
    put_pixels(img, [(19, 13), (18, 12)], col("ink", 1))
    put_pixels(img, [(18, 13)], col("ink", 2))
    put_pixels(img, [(17, 14)], col("rooftile", 1))
    put_pixels(img, [(17, 13)], col("pink", 2))
    put_pixels(img, [(17, 12)], col("pink", 3))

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
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-violet-geode": (draw_fa_violet_geode(), (32, 32)),
    }

    for sprite_id, (sprite_img, size) in sprites.items():
        validate_sprite(sprite_img, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()