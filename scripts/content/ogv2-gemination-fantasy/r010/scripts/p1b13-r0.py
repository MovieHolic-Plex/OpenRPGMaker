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


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def build_allowed_rgbs() -> set[tuple[int, int, int]]:
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed.add((rgba[0], rgba[1], rgba[2]))
    return allowed


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], allowed_rgbs: set[tuple[int, int, int]]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    width, height = img.size
    px = img.load()
    for y in range(height):
        for x in range(width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgbs:
                raise ValueError(f"Color {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) is not in palette")


def draw_familiar_slipper_bed() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Ramps
    s0, s1 = col("asphalt", 0), col("asphalt", 1)
    w0, w1, w2, w3 = col("wood", 0), col("wood", 1), col("wood", 2), col("wood", 3)
    m0, m1, m2, m3, m4, m5 = [col("moss", i) for i in range(6)]
    p0, p1, p2, p3, p4 = [col("pink", i) for i in range(5)]
    y0, y1, y2, y3, y4, y5 = [col("yellow", i) for i in range(6)]

    # 1. Soft opaque contact shadow under the sole and behind the curved heel
    draw.line([(7, 15), (28, 15)], fill=s1)
    draw.line([(9, 15), (26, 15)], fill=s0)
    draw.rectangle([28, 14, 29, 14], fill=s0)
    draw.point((30, 14), fill=s1)
    draw.rectangle([29, 13, 30, 13], fill=s0)
    draw.point((31, 13), fill=s1)
    draw.point((30, 12), fill=s0)
    draw.point((30, 11), fill=s1)

    # 2. Stitched dark wood/leather sole along bottom front face
    draw.line([(6, 14), (27, 14)], fill=w0)
    draw.line([(5, 13), (28, 13)], fill=w0)
    draw.line([(6, 13), (7, 13)], fill=w3)
    draw.line([(8, 13), (18, 13)], fill=w2)
    draw.line([(19, 13), (27, 13)], fill=w1)
    draw.point([(9, 13), (14, 13)], fill=w3)
    draw.point((16, 13), fill=w1)

    # 3. Moss-green felt slipper: curled high pointed toe (left)
    draw.line([(3, 1), (7, 1)], fill=m0)
    draw.line([(2, 2), (8, 2)], fill=m0)
    draw.point((3, 2), fill=m5)
    draw.line([(4, 2), (5, 2)], fill=m4)
    draw.point((6, 2), fill=m3)
    draw.point((7, 2), fill=m2)

    draw.line([(1, 3), (8, 3)], fill=m0)
    draw.point((2, 3), fill=m5)
    draw.point((3, 3), fill=m4)
    draw.point((4, 3), fill=m3)
    draw.point((7, 3), fill=m2)

    draw.line([(1, 4), (5, 4)], fill=m0)
    draw.line([(2, 4), (3, 4)], fill=m4)
    draw.point((4, 4), fill=m3)
    draw.line([(7, 4), (8, 4)], fill=m0)

    draw.line([(1, 5), (5, 5)], fill=m0)
    draw.line([(2, 5), (3, 5)], fill=m4)
    draw.point((4, 5), fill=m3)

    draw.line([(1, 6), (8, 6)], fill=m0)
    draw.point((2, 6), fill=m4)
    draw.point((3, 6), fill=m5)
    draw.point((4, 6), fill=m4)
    draw.point((5, 6), fill=m3)

    # 4. Moss-green felt vamp (3/4 top plane & front wall), throat, and open heel collar
    draw.point((15, 5), fill=m0)
    draw.point((15, 6), fill=m3)
    draw.point((29, 6), fill=m0)

    draw.line([(2, 7), (8, 7)], fill=m3)
    draw.point((2, 7), fill=m0)
    draw.line([(4, 7), (7, 7)], fill=m4)
    draw.point((15, 7), fill=m3)
    draw.point((29, 7), fill=m3)
    draw.point((30, 7), fill=m0)

    draw.line([(2, 8), (8, 8)], fill=m3)
    draw.point((2, 8), fill=m0)
    draw.line([(4, 8), (7, 8)], fill=m4)
    draw.point((6, 8), fill=m5)
    draw.point((15, 8), fill=m3)
    draw.point((16, 8), fill=m4)
    draw.point((28, 8), fill=m4)
    draw.point((29, 8), fill=m2)
    draw.point((30, 8), fill=m0)

    draw.line([(3, 9), (8, 9)], fill=m3)
    draw.point((3, 9), fill=m0)
    draw.point((4, 9), fill=m2)
    draw.point((7, 9), fill=m4)
    draw.point((15, 9), fill=m3)
    draw.line([(16, 9), (17, 9)], fill=m4)
    draw.point((27, 9), fill=m4)
    draw.point((28, 9), fill=m3)
    draw.point((29, 9), fill=m2)
    draw.point((30, 9), fill=m0)

    draw.line([(3, 10), (9, 10)], fill=m2)
    draw.point((3, 10), fill=m0)
    draw.line([(6, 10), (7, 10)], fill=m3)
    draw.point((14, 10), fill=m3)
    draw.line([(15, 10), (19, 10)], fill=m4)
    draw.line([(25, 10), (26, 10)], fill=m4)
    draw.point((27, 10), fill=m3)
    draw.point((28, 10), fill=m2)
    draw.point((29, 10), fill=m1)
    draw.point((30, 10), fill=m0)

    draw.line([(4, 11), (10, 11)], fill=m2)
    draw.point((4, 11), fill=m0)
    draw.line([(9, 11), (10, 11)], fill=m1)
    draw.line([(13, 11), (29, 11)], fill=m3)
    draw.point((13, 11), fill=m2)
    draw.line([(19, 11), (23, 11)], fill=m4)
    draw.line([(25, 11), (27, 11)], fill=m2)
    draw.point((28, 11), fill=m1)
    draw.point((29, 11), fill=m0)

    draw.line([(5, 12), (29, 12)], fill=m2)
    draw.point((5, 12), fill=m0)
    draw.point((6, 12), fill=m1)
    draw.line([(9, 12), (12, 12)], fill=m1)
    draw.point((16, 12), fill=m1)
    draw.line([(23, 12), (28, 12)], fill=m1)
    draw.point((29, 12), fill=m0)

    # 5. Round plum cushion filling the open heel (3/4 top dome + central tuft + front puff)
    draw.line([(19, 2), (25, 2)], fill=p0)
    draw.line([(17, 3), (27, 3)], fill=p0)
    draw.line([(19, 3), (22, 3)], fill=p4)
    draw.line([(23, 3), (25, 3)], fill=p3)

    draw.rectangle([16, 4, 28, 7], outline=p0, fill=p3)
    draw.line([(17, 4), (19, 4)], fill=p4)
    draw.point((27, 4), fill=p2)

    draw.line([(17, 5), (18, 5)], fill=p4)
    draw.point((22, 5), fill=p2)
    draw.point((23, 5), fill=p1)
    draw.point((24, 5), fill=p2)
    draw.point((27, 5), fill=p2)

    draw.point((17, 6), fill=p4)
    draw.point((21, 6), fill=p2)
    draw.point((22, 6), fill=p1)
    draw.point((24, 6), fill=p2)
    draw.point((27, 6), fill=p2)

    draw.line([(20, 7), (22, 7)], fill=p2)
    draw.line([(25, 7), (26, 7)], fill=p2)
    draw.point((27, 7), fill=p1)

    draw.line([(17, 8), (27, 8)], fill=p2)
    draw.point([(17, 8), (27, 8)], fill=p0)
    draw.line([(24, 8), (26, 8)], fill=p1)

    draw.line([(18, 9), (26, 9)], fill=p0)
    draw.line([(20, 9), (24, 9)], fill=p1)

    draw.line([(20, 10), (24, 10)], fill=p0)

    # 6. Brass buckle & instep strap tip in front of the open heel
    draw.line([(10, 4), (13, 4)], fill=y0)
    draw.rectangle([9, 5, 14, 8], outline=y0)
    draw.line([(10, 9), (13, 9)], fill=y0)

    draw.point((10, 5), fill=y5)
    draw.line([(11, 5), (12, 5)], fill=y4)
    draw.point((13, 5), fill=y3)

    draw.point((10, 6), fill=y4)
    draw.point((11, 6), fill=m0)
    draw.point((12, 6), fill=y3)
    draw.point((13, 6), fill=y2)

    draw.point((10, 7), fill=y3)
    draw.point((11, 7), fill=m1)
    draw.point((12, 7), fill=m0)
    draw.point((13, 7), fill=y2)

    draw.point((10, 8), fill=y2)
    draw.point((11, 8), fill=y3)
    draw.point((12, 8), fill=y2)
    draw.point((13, 8), fill=y1)

    draw.point([(9, 9), (14, 9)], fill=m0)
    draw.line([(10, 10), (13, 10)], fill=m0)
    draw.point((11, 10), fill=m2)
    draw.point((12, 10), fill=m1)
    draw.line([(11, 11), (12, 11)], fill=m0)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    allowed_rgbs = build_allowed_rgbs()

    sprite = draw_familiar_slipper_bed()
    validate_sprite(sprite, (32, 16), allowed_rgbs)

    out_path = os.path.join(out_dir, "fa-familiar-slipper-bed.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()