import math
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_grid_map(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    legend: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(img, x0 + dx, y0 + dy, legend[ch])


def draw_split_pine_billet() -> Image.Image:
    """16x16 split pine half-log lying on its flat bevelled side in 3/4 view:
    rough dark-brown bark on its rounded back, pale split wood face with grain
    lines and glistening amber resin drops, and a D-shaped saw-cut right end."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    legend = {
        "S": PAL["ink"][0],
        "s": PAL["pavement"][0],
        "K": PAL["darkwood"][0],
        "b": PAL["darkwood"][2],
        "B": PAL["wood"][2],
        "M": PAL["wood"][3],
        "H": PAL["wood"][4],
        "W": PAL["wood"][1],
        "g": PAL["cedar"][3],
        "c": PAL["cedar"][5],
        "e": PAL["cedar"][4],
        "p": PAL["cream"][4],
        "P": PAL["cream"][5],
        "r": PAL["orange"][2],
        "R": PAL["orange"][3],
        "A": PAL["orange"][4],
    }

    rows = [
        "................",
        "...KKK..........",
        "..KHMbKKK.......",
        ".KHbMHMbHKKK....",
        ".KMHBbMHBMbBK...",
        ".KBPPPBbMHbMBK..",
        ".WPPggPPBMBbMBK.",
        ".WPARPPggPWecBK.",
        ".WpPPgPPpPWcgeK.",
        ".WcpggpARpWeRcK.",
        "..WWcpppggWcreK.",
        "..SSWWWcpcWecKS.",
        "....sSSWWWKKKSs.",
        ".......sSSSSSs..",
        "................",
        "................",
    ]
    assert len(rows) == 16 and all(len(r) == 16 for r in rows)
    draw_grid_map(img, 0, 0, rows, legend)
    return img


def draw_log_end_7x7(img: Image.Image, x0: int, y0: int, variant: int = 0) -> None:
    """7x7 round brown firewood log end with bark collar and concentric growth rings."""
    legend = {
        "K": PAL["darkwood"][0],
        "b": PAL["darkwood"][1],
        "B": PAL["darkwood"][2],
        "L": PAL["cedar"][4] if variant == 0 else PAL["wood"][6],
        "c": PAL["wood"][5],
        "M": PAL["wood"][4],
        "D": PAL["wood"][3],
        "r": PAL["wood"][3] if variant == 0 else PAL["cedar"][2],
        "P": PAL["wood"][1],
    }
    rows = [
        "..BBB..",
        ".BLLcM.",
        "BLrLrcK",
        "BLLPcMK",
        "BcrcrDK",
        ".bMDDK.",
        "..KKK..",
    ]
    draw_grid_map(img, x0, y0, rows, legend)


def draw_log_end_6x7(img: Image.Image, x0: int, y0: int) -> None:
    """6x7 round brown firewood log end with bark collar and tree ring."""
    legend = {
        "K": PAL["darkwood"][0],
        "b": PAL["darkwood"][1],
        "B": PAL["darkwood"][2],
        "L": PAL["cedar"][4],
        "c": PAL["wood"][5],
        "M": PAL["wood"][4],
        "D": PAL["wood"][3],
        "r": PAL["wood"][3],
        "P": PAL["wood"][1],
    }
    rows = [
        ".BBBB.",
        "BLLcMK",
        "BLrLcK",
        "BLPcMK",
        "BcrcDK",
        "bMDDDK",
        ".KKKK.",
    ]
    draw_grid_map(img, x0, y0, rows, legend)


def draw_log_end_4x5(img: Image.Image, x0: int, y0: int) -> None:
    """4x5 smaller round branch log tucked into upper corners."""
    legend = {
        "K": PAL["darkwood"][0],
        "B": PAL["darkwood"][2],
        "L": PAL["wood"][5],
        "M": PAL["wood"][4],
        "D": PAL["wood"][3],
        "P": PAL["wood"][1],
    }
    rows = [
        ".BB.",
        "BLMK",
        "BLPK",
        "KMDK",
        ".KK.",
    ]
    draw_grid_map(img, x0, y0, rows, legend)


def draw_stacked_firewood_chair() -> Image.Image:
    """32x48 tall-backed oak camp chair with square canvas seat in 3/4 top-down
    view; open bay beneath the seat packed with neatly stacked round brown
    firewood logs seen end-on with concentric tree rings."""
    random.seed(42)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    c_sh0 = PAL["ink"][0]
    c_sh1 = PAL["pavement"][0]

    o0 = PAL["cha"][0]  # darkest oak outline
    o1 = PAL["cha"][1]
    o2 = PAL["cha"][2]
    o3 = PAL["cha"][3]
    o4 = PAL["cha"][4]
    o5 = PAL["cha"][5]
    o6 = PAL["cha"][6]
    o7 = PAL["cha"][7]

    # 1. Ground contact shadow
    fill_rect(draw, 2, 45, 29, 45, c_sh0)
    put_px(img, 1, 45, c_sh1)
    put_px(img, 30, 45, c_sh1)
    fill_rect(draw, 2, 46, 6, 46, c_sh0)
    fill_rect(draw, 25, 46, 29, 46, c_sh0)
    fill_rect(draw, 7, 46, 24, 46, c_sh1)

    # 2. Recessed shadow cavity under seat for stacked firewood
    fill_rect(draw, 6, 32, 25, 44, PAL["darkwood"][0])

    # Small tucked upper-tier round logs at back/corners of the stack
    draw_log_end_4x5(img, 6, 32)
    draw_log_end_4x5(img, 22, 32)
    draw_log_end_6x7(img, 13, 31)

    # Second tier: two 7x7 round ringed brown logs nestled in valleys
    draw_log_end_7x7(img, 9, 33, variant=1)
    draw_log_end_7x7(img, 16, 33, variant=0)

    # Bottom tier: three round ringed brown logs resting on ground/base
    draw_log_end_7x7(img, 6, 38, variant=0)
    draw_log_end_6x7(img, 13, 38)
    draw_log_end_7x7(img, 19, 38, variant=1)

    # Seat overhang cast shadow onto top row of logs
    for x in range(6, 26):
        r, g, b, a = img.getpixel((x, 32))
        if a == 255 and (r, g, b) != PAL["darkwood"][0][:3]:
            put_px(img, x, 32, PAL["darkwood"][1])

    # 3. Rear cross-battens joining the two tall oak backrest planks
    for by in (6, 13):
        fill_rect(draw, 14, by, 17, by, o0)
        fill_rect(draw, 14, by + 1, 17, by + 1, o3)
        fill_rect(draw, 14, by + 2, 17, by + 2, o2)
        fill_rect(draw, 14, by + 3, 17, by + 3, o0)

    # 4. Two tall vertical oak planks rising behind the square seat (y = 2..19)
    plank_specs = [(5, 14, True), (17, 26, False)]
    for px0, px1, is_left in plank_specs:
        # Outer dark oak contour
        fill_rect(draw, px0, 2, px1, 19, o0)
        # Top thickness horizontal plane (y = 3..4) for 3/4 view depth
        for x in range(px0 + 1, px1):
            if is_left and x <= px0 + 3:
                put_px(img, x, 3, o7)
            elif x <= px1 - 2:
                put_px(img, x, 3, o6)
            else:
                put_px(img, x, 3, o5)
            put_px(img, x, 4, o6 if x <= px1 - 3 else o5)

        # Front vertical oak face (y = 5..18)
        for y in range(5, 19):
            for x in range(px0 + 1, px1):
                if x == px0 + 1:
                    col = o6 if (is_left and y < 11) else o5
                elif x == px1 - 1:
                    col = o2  # right-side thickness bevel shadow
                elif x == px1 - 2:
                    col = o3
                else:
                    col = o5 if (is_left and y < 9) else o4
                put_px(img, x, y, col)

        # Subtle vertical oak grain lines
        for y in range(6, 18):
            if y % 4 != 0:
                put_px(img, px0 + 3, y, o3 if y > 11 else o4)
            if (y + 2) % 3 != 0:
                put_px(img, px0 + 6, y, o3)

        # Wooden dowel pegs where planks join rear cross-battens
        for py in (7, 14):
            for dx in (2, 7):
                put_px(img, px0 + dx, py, o6)
                put_px(img, px0 + dx, py + 1, o2)

    # 5. Square canvas seat & oak seat frame in 3/4 top-down perspective (y = 18..31)
    # Rear section (y = 18..21, x = 3..28) stepping 1px wider toward viewer (y = 22..31, x = 2..29)
    fill_rect(draw, 3, 18, 28, 21, o0)
    fill_rect(draw, 2, 22, 29, 31, o0)

    # Top horizontal oak seat rails surrounding the canvas inset
    fill_rect(draw, 4, 19, 27, 21, o4)
    fill_rect(draw, 3, 22, 28, 27, o5)

    # Top-left lighting & right-side shading across horizontal oak frame
    fill_rect(draw, 4, 19, 10, 21, o5)
    fill_rect(draw, 3, 22, 6, 27, o6)
    fill_rect(draw, 25, 19, 27, 21, o3)
    fill_rect(draw, 26, 22, 28, 27, o4)
    fill_rect(draw, 3, 28, 18, 28, o6)  # bright front-top oak bevel lip
    fill_rect(draw, 19, 28, 28, 28, o5)

    # Mortise joint shadow where the two backrest planks meet rear seat rail
    fill_rect(draw, 5, 18, 14, 18, o1)
    fill_rect(draw, 17, 18, 26, 18, o1)
    fill_rect(draw, 6, 19, 14, 19, o2)
    fill_rect(draw, 18, 19, 26, 19, o2)

    # Square stretched canvas seat inset (x = 6..25, y = 20..26)
    c_hem = PAL["straw"][1]
    c_shd = PAL["straw"][2]
    c_mid = PAL["straw"][3]
    c_lit = PAL["straw"][4]
    c_hi = PAL["straw"][5]

    fill_rect(draw, 6, 20, 25, 26, c_hem)
    for y in range(21, 26):
        for x in range(7, 25):
            # Concave sitting contour in center-right + woven canvas texture
            in_depression = (11 <= x <= 21) and (22 <= y <= 24)
            if x <= 10 and y <= 22:
                col = c_hi if (x + y) % 2 == 0 else c_lit
            elif in_depression:
                col = c_shd if (x + y) % 2 == 1 else c_mid
            elif x >= 21 or y == 25:
                col = c_mid if (x + y) % 2 == 0 else c_shd
            else:
                col = c_lit if (x + y) % 2 == 0 else c_mid
            put_px(img, x, y, col)

    # Corner steel grommets / tacks securing canvas to oak seat frame
    for rx, ry in ((6, 20), (25, 20), (6, 26), (25, 26)):
        put_px(img, rx, ry, PAL["steel"][4] if rx < 16 else PAL["steel"][3])

    # Front vertical oak seat apron (y = 29..30; y = 31 is o0 lower outline)
    for x in range(3, 29):
        if x < 12:
            c_top, c_bot = o4, o3
        elif x < 23:
            c_top, c_bot = o3, o2
        else:
            c_top, c_bot = o2, o1
        put_px(img, x, 29, c_top)
        put_px(img, x, 30, c_bot)
    # Horizontal grain highlight & corner tenon pegs on front apron
    fill_rect(draw, 7, 29, 14, 29, o5)
    put_px(img, 4, 29, o6)
    put_px(img, 27, 29, o5)

    # 6. Sturdy front oak legs flanking the stacked firewood bay (y = 31..45)
    # Left front oak leg (x = 2..5)
    fill_rect(draw, 2, 31, 5, 45, o0)
    for y in range(32, 45):
        put_px(img, 3, y, o5 if y < 38 else o4)
        put_px(img, 4, y, o3 if y % 5 != 0 else o2)

    # Right front oak leg (x = 26..29)
    fill_rect(draw, 26, 31, 29, 45, o0)
    for y in range(32, 45):
        put_px(img, 27, y, o4 if y < 37 else o3)
        put_px(img, 28, y, o2 if y < 41 else o1)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-split-pine-billet", (16, 16), draw_split_pine_billet()),
        ("fa-camp-stacked-firewood-chair", (32, 48), draw_stacked_firewood_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()