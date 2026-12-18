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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def draw_contact_shadows(img: Image.Image) -> None:
    sh_dark = RAMP["asphalt"][1]
    sh_soft = RAMP["asphalt"][2]

    # Left closed tin shadow
    px(img, 11, 12, sh_soft)
    px(img, 3, 13, sh_soft)
    hline(img, 9, 10, 13, sh_dark)
    hline(img, 4, 9, 14, sh_dark)
    px(img, 10, 14, sh_soft)

    # Middle open tin shadow
    hline(img, 23, 24, 12, sh_dark)
    px(img, 15, 13, sh_soft)
    hline(img, 21, 25, 13, sh_dark)
    hline(img, 16, 21, 14, sh_dark)
    px(img, 22, 14, sh_soft)

    # Right leaning lid shadow
    px(img, 30, 13, sh_soft)
    hline(img, 26, 29, 14, sh_dark)
    px(img, 30, 14, sh_soft)


def draw_closed_tin(img: Image.Image) -> None:
    st = RAMP["steel"]
    cw = RAMP["coolwhite"]

    # y=2: top outline of round plain lid
    hline(img, 4, 8, 2, st[0])

    # y=3: upper lid curve
    hline(img, 2, 3, 3, st[0])
    hline(img, 9, 10, 3, st[0])
    hline(img, 4, 5, 3, cw[5])
    hline(img, 6, 7, 3, cw[4])
    px(img, 8, 3, cw[3])

    # y=4..6: flat smooth plain silver lid top
    px(img, 1, 4, st[0])
    px(img, 11, 4, st[0])
    px(img, 2, 4, cw[4])
    hline(img, 3, 4, 4, cw[5])
    hline(img, 5, 6, 4, cw[4])
    hline(img, 7, 8, 4, cw[3])
    px(img, 9, 4, st[6])
    px(img, 10, 4, st[5])

    px(img, 1, 5, st[0])
    px(img, 11, 5, st[0])
    hline(img, 2, 3, 5, cw[5])
    hline(img, 4, 5, 5, cw[4])
    hline(img, 6, 7, 5, cw[3])
    hline(img, 8, 9, 5, st[6])
    px(img, 10, 5, st[5])

    px(img, 1, 6, st[0])
    px(img, 11, 6, st[0])
    hline(img, 2, 4, 6, cw[4])
    hline(img, 5, 6, 6, cw[3])
    hline(img, 7, 8, 6, st[6])
    hline(img, 9, 10, 6, st[5])

    # y=7: front lid bevel transition on outer curves
    px(img, 1, 7, st[0])
    px(img, 11, 7, st[0])
    hline(img, 2, 3, 7, cw[5])
    hline(img, 4, 5, 7, cw[3])
    hline(img, 6, 7, 7, st[6])
    px(img, 8, 7, st[5])
    px(img, 9, 7, st[6])
    px(img, 10, 7, st[5])

    # y=8: front lid bright rim bevel + lid skirt sides
    px(img, 1, 8, st[0])
    px(img, 11, 8, st[0])
    px(img, 2, 8, st[4])
    px(img, 3, 8, cw[4])
    hline(img, 4, 6, 8, cw[5])
    hline(img, 7, 8, 8, cw[4])
    px(img, 9, 8, st[4])
    px(img, 10, 8, st[3])

    # y=9: lid skirt center + curved closed lid seam sides
    px(img, 1, 9, st[0])
    px(img, 11, 9, st[0])
    hline(img, 2, 3, 9, st[2])
    px(img, 4, 9, cw[4])
    px(img, 5, 9, st[6])
    hline(img, 6, 7, 9, st[5])
    px(img, 8, 9, st[4])
    hline(img, 9, 10, 9, st[1])

    # y=10: curved closed lid seam center + lower tin cylinder sides
    px(img, 1, 10, st[0])
    px(img, 11, 10, st[0])
    px(img, 2, 10, st[4])
    px(img, 3, 10, cw[4])
    hline(img, 4, 6, 10, st[2])
    hline(img, 7, 8, 10, st[1])
    px(img, 9, 10, st[3])
    px(img, 10, 10, st[2])

    # y=11: lower silver cylinder front wall
    px(img, 1, 11, st[0])
    px(img, 11, 11, st[0])
    px(img, 2, 11, st[4])
    hline(img, 3, 4, 11, cw[4])
    px(img, 5, 11, st[6])
    hline(img, 6, 7, 11, st[5])
    px(img, 8, 11, st[4])
    px(img, 9, 11, st[3])
    px(img, 10, 11, st[2])

    # y=12: lower cylinder bottom curve
    hline(img, 2, 3, 12, st[0])
    hline(img, 9, 10, 12, st[0])
    px(img, 4, 12, cw[4])
    px(img, 5, 12, st[6])
    hline(img, 6, 7, 12, st[5])
    px(img, 8, 12, st[3])

    # y=13: bottom outline
    hline(img, 4, 8, 13, st[0])


def draw_open_tin(img: Image.Image) -> None:
    st = RAMP["steel"]
    cw = RAMP["coolwhite"]
    yl = RAMP["yellow"]
    cr = RAMP["cream"]

    # y=3: back outer outline of open tin
    hline(img, 16, 20, 3, st[0])

    # y=4: back bright silver rim
    hline(img, 14, 15, 4, st[0])
    hline(img, 21, 22, 4, st[0])
    hline(img, 16, 17, 4, cw[5])
    hline(img, 18, 19, 4, cw[4])
    px(img, 20, 4, st[6])

    # y=5..8: clean round silver rim enclosing pale yellow salve
    px(img, 13, 5, st[0])
    px(img, 23, 5, st[0])
    hline(img, 14, 15, 5, cw[5])
    px(img, 16, 5, yl[3])
    hline(img, 17, 18, 5, yl[5])
    hline(img, 19, 20, 5, yl[4])
    px(img, 21, 5, st[6])
    px(img, 22, 5, st[5])

    px(img, 13, 6, st[0])
    px(img, 23, 6, st[0])
    px(img, 14, 6, cw[5])
    px(img, 15, 6, yl[3])
    px(img, 16, 6, yl[5])
    hline(img, 17, 18, 6, cr[6])
    px(img, 19, 6, yl[5])
    px(img, 20, 6, yl[4])
    px(img, 21, 6, yl[3])
    px(img, 22, 6, st[5])

    px(img, 13, 7, st[0])
    px(img, 23, 7, st[0])
    px(img, 14, 7, cw[4])
    px(img, 15, 7, yl[4])
    hline(img, 16, 18, 7, yl[5])
    hline(img, 19, 20, 7, yl[4])
    px(img, 21, 7, yl[3])
    px(img, 22, 7, st[4])

    px(img, 13, 8, st[0])
    px(img, 23, 8, st[0])
    px(img, 14, 8, cw[4])
    px(img, 15, 8, cw[5])
    hline(img, 16, 18, 8, yl[4])
    hline(img, 19, 20, 8, yl[3])
    px(img, 21, 8, st[5])
    px(img, 22, 8, st[4])

    # y=9: bright silver front rim + rolled underside crease sides
    px(img, 13, 9, st[0])
    px(img, 23, 9, st[0])
    hline(img, 14, 15, 9, st[2])
    hline(img, 16, 18, 9, cw[5])
    px(img, 19, 9, cw[4])
    px(img, 20, 9, st[6])
    hline(img, 21, 22, 9, st[1])

    # y=10: rolled front rim crease + silver cylinder wall sides
    px(img, 13, 10, st[0])
    px(img, 14, 10, st[4])
    px(img, 15, 10, cw[4])
    hline(img, 16, 18, 10, st[2])
    hline(img, 19, 20, 10, st[1])
    px(img, 21, 10, st[3])
    px(img, 22, 10, st[2])
    px(img, 23, 10, st[1])

    # y=11: front silver cylinder wall
    px(img, 13, 11, st[0])
    px(img, 14, 11, st[4])
    hline(img, 15, 16, 11, cw[4])
    px(img, 17, 11, st[6])
    hline(img, 18, 19, 11, st[5])
    px(img, 20, 11, st[4])
    px(img, 21, 11, st[3])
    px(img, 22, 11, st[2])
    px(img, 23, 11, st[1])

    # y=12: bottom curve of cylinder wall
    hline(img, 14, 15, 12, st[0])
    hline(img, 21, 22, 12, st[0])
    px(img, 16, 12, cw[4])
    px(img, 17, 12, st[6])
    hline(img, 18, 19, 12, st[5])
    px(img, 20, 12, st[3])

    # y=13: bottom outline
    hline(img, 16, 20, 13, st[0])


def draw_leaning_lid(img: Image.Image) -> None:
    st = RAMP["steel"]
    cw = RAMP["coolwhite"]

    # y=3: top arc of leaning round silver lid
    hline(img, 24, 27, 3, st[0])

    # y=4..12: tilted round lid leaning against right rim of open tin
    px(img, 23, 4, st[0])
    px(img, 24, 4, cw[5])
    hline(img, 25, 26, 4, cw[4])
    px(img, 27, 4, cw[3])
    px(img, 28, 4, st[0])

    px(img, 23, 5, st[0])
    px(img, 24, 5, st[4])
    px(img, 25, 5, cw[5])
    hline(img, 26, 27, 5, cw[4])
    px(img, 28, 5, cw[3])
    px(img, 29, 5, st[0])

    px(img, 23, 6, st[0])
    px(img, 24, 6, st[4])
    px(img, 25, 6, cw[5])
    px(img, 26, 6, cw[4])
    px(img, 27, 6, cw[3])
    px(img, 28, 6, st[6])
    px(img, 29, 6, st[0])

    px(img, 23, 7, st[0])
    px(img, 24, 7, st[3])
    px(img, 25, 7, cw[5])
    px(img, 26, 7, cw[4])
    px(img, 27, 7, cw[3])
    px(img, 28, 7, st[6])
    px(img, 29, 7, st[5])
    px(img, 30, 7, st[0])

    px(img, 23, 8, st[0])
    px(img, 24, 8, st[3])
    px(img, 25, 8, cw[4])
    px(img, 26, 8, cw[3])
    hline(img, 27, 28, 8, st[6])
    px(img, 29, 8, st[5])
    px(img, 30, 8, st[0])

    px(img, 23, 9, st[0])
    px(img, 24, 9, st[2])
    px(img, 25, 9, cw[4])
    px(img, 26, 9, st[6])
    hline(img, 27, 28, 9, st[5])
    px(img, 29, 9, st[4])
    px(img, 30, 9, st[0])

    px(img, 24, 10, st[0])
    px(img, 25, 10, st[2])
    px(img, 26, 10, cw[3])
    hline(img, 27, 28, 10, st[5])
    px(img, 29, 10, st[4])
    px(img, 30, 10, st[0])

    px(img, 24, 11, st[0])
    px(img, 25, 11, st[2])
    px(img, 26, 11, st[6])
    px(img, 27, 11, st[5])
    px(img, 28, 11, st[4])
    px(img, 29, 11, st[3])
    px(img, 30, 11, st[0])

    px(img, 25, 12, st[0])
    px(img, 26, 12, st[2])
    px(img, 27, 12, st[5])
    px(img, 28, 12, st[4])
    px(img, 29, 12, st[3])
    px(img, 30, 12, st[0])

    # y=13: bottom edge resting on floor
    hline(img, 26, 29, 13, st[0])


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                    )


def build_tilted_salve_tins() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw_contact_shadows(img)
    draw_closed_tin(img)
    draw_open_tin(img)
    draw_leaning_lid(img)
    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_tilted_salve_tins()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-tilted-salve-tins.png"), format="PNG")


if __name__ == "__main__":
    main()