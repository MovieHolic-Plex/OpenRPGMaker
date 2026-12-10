import os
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


def hex_to_rgba(hex_str):
    return (
        int(hex_str[1:3], 16),
        int(hex_str[3:5], 16),
        int(hex_str[5:7], 16),
        255,
    )


RAMP = {}
ALLOWED_RGB = []
for _ramp_name, _cols in PALETTE.items():
    _rgba_list = []
    for _hex in _cols:
        _c = hex_to_rgba(_hex)
        _rgba_list.append(_c)
        _rgb = (_c[0], _c[1], _c[2])
        if _rgb not in ALLOWED_RGB:
            ALLOWED_RGB.append(_rgb)
    RAMP[_ramp_name] = _rgba_list


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def in_mask(rows, x0, y0, x, y):
    ry = y - y0
    rx = x - x0
    if 0 <= ry < len(rows) and 0 <= rx < len(rows[ry]):
        return rows[ry][rx] == "#"
    return False


def in_extruded_plug(rows, x0, y0, x, y):
    return (
        in_mask(rows, x0, y0, x, y)
        or in_mask(rows, x0, y0, x, y - 1)
        or in_mask(rows, x0, y0, x, y - 2)
    )


def draw_star_puzzle_block():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ibu = RAMP["ibushi"]
    stn = RAMP["stone"]
    kur = RAMP["kuro"]

    # Contact shadow under the main stone block
    fill_rect(img, 3, 29, 19, 29, kur[0])
    fill_rect(img, 19, 28, 20, 28, kur[0])
    put_px(img, 20, 27, kur[1])

    # Waist-high square basalt block outer outline (x=1..19, y=2..28)
    fill_rect(img, 2, 2, 18, 2, ibu[0])
    fill_rect(img, 2, 28, 18, 28, ibu[0])
    fill_rect(img, 1, 3, 1, 27, ibu[0])
    fill_rect(img, 19, 3, 19, 27, ibu[0])
    put_px(img, 2, 3, ibu[0])
    put_px(img, 18, 3, ibu[0])
    put_px(img, 2, 27, ibu[0])
    put_px(img, 18, 27, ibu[0])

    # Top horizontal plane (y=3..13, x=2..18) - ~42% of block height
    for y in range(3, 14):
        for x in range(2, 19):
            if (x == 2 and y == 3) or (x == 18 and y == 3):
                continue
            if y == 3 or x == 2:
                col = ibu[6]
            elif x + y <= 18:
                col = ibu[5]
            else:
                col = ibu[4]
            put_px(img, x, y, col)

    put_px(img, 3, 4, ibu[7])
    put_px(img, 4, 3, ibu[7])
    put_px(img, 17, 12, ibu[3])

    # Front-top horizontal bevel ridge separating top plane and front face (y=14)
    for x in range(2, 19):
        if x <= 11:
            put_px(img, x, 14, ibu[6])
        elif x <= 16:
            put_px(img, x, 14, ibu[5])
        else:
            put_px(img, x, 14, ibu[4])
    put_px(img, 3, 14, ibu[7])
    put_px(img, 4, 14, ibu[7])

    # Plain dressed stone front face (y=15..27, x=2..18) with clean top-left shading
    for y in range(15, 28):
        for x in range(2, 19):
            if (x == 2 and y == 27) or (x == 18 and y == 27):
                continue
            if y == 27:
                col = ibu[1]
            elif x == 18:
                col = ibu[1] if y >= 19 else ibu[2]
            elif x == 2:
                col = ibu[4] if y <= 21 else ibu[3]
            else:
                score = (x - 2) * 10 + (y - 15) * 12
                if y == 15 and x <= 10:
                    col = ibu[4]
                elif score < 115:
                    col = ibu[3]
                elif score < 215:
                    col = ibu[2]
                else:
                    col = ibu[1]
            put_px(img, x, y, col)

    # Subtle asymmetric surface weathering on plain front face
    put_px(img, 16, 18, ibu[1])
    put_px(img, 17, 18, ibu[1])
    put_px(img, 5, 24, ibu[2])
    put_px(img, 6, 24, ibu[2])
    put_px(img, 4, 17, ibu[4])

    # Carved 5-pointed star recess on the TOP plane (x0=5..15, y0=4..11)
    recess_rows = [
        ".....#.....",
        "....###....",
        "###########",
        ".#########.",
        "..#######..",
        "..###.###..",
        ".###...###.",
        ".#.......#.",
    ]
    rx0, ry0 = 5, 4

    # Outer rim bevel highlights around carved star recess
    for y in range(3, 14):
        for x in range(2, 18):
            if not in_mask(recess_rows, rx0, ry0, x, y):
                if in_mask(recess_rows, rx0, ry0, x, y - 1) or in_mask(
                    recess_rows, rx0, ry0, x - 1, y
                ):
                    put_px(img, x, y, ibu[6])
                elif in_mask(recess_rows, rx0, ry0, x, y + 1):
                    put_px(img, x, y, ibu[4])
    put_px(img, 10, 9, ibu[7])
    put_px(img, 11, 10, ibu[6])

    # Deep recessed star interior with visible north inner wall and dark floor
    for y in range(ry0, ry0 + len(recess_rows)):
        for x in range(rx0, rx0 + 11):
            if in_mask(recess_rows, rx0, ry0, x, y):
                north_clear = not in_mask(recess_rows, rx0, ry0, x, y - 1)
                north2_clear = not in_mask(recess_rows, rx0, ry0, x, y - 2)
                south_in = in_mask(recess_rows, rx0, ry0, x, y + 1)
                if north_clear and south_in:
                    col = ibu[2] if x >= 10 else ibu[1]
                elif north2_clear and south_in:
                    col = ibu[0]
                else:
                    col = kur[0]
                put_px(img, x, y, col)

    # Matching carved star stone lying beside the block on the floor (x=22..30, y=19..27)
    plug_rows = [
        "....#....",
        "...###...",
        "#########",
        ".#######.",
        "..#####..",
        ".###.###.",
        ".#.....#.",
    ]
    px0, py0 = 22, 19
    cx_plug = 26

    # Contact shadow and dark stone[0] outline around loose star stone
    for y in range(18, 30):
        for x in range(21, 32):
            if not in_extruded_plug(plug_rows, px0, py0, x, y):
                adj = (
                    in_extruded_plug(plug_rows, px0, py0, x - 1, y)
                    or in_extruded_plug(plug_rows, px0, py0, x + 1, y)
                    or in_extruded_plug(plug_rows, px0, py0, x, y - 1)
                    or in_extruded_plug(plug_rows, px0, py0, x, y + 1)
                )
                if adj:
                    put_px(img, x, y, stn[0])
                    if in_extruded_plug(plug_rows, px0, py0, x, y - 1) and (y + 1 < 32):
                        if not in_extruded_plug(plug_rows, px0, py0, x, y + 1):
                            put_px(img, x, y + 1, kur[0])

    # Extruded 3D side walls and lit top star face of the loose star stone
    for y in range(py0, py0 + len(plug_rows) + 2):
        for x in range(px0, px0 + 9):
            if in_mask(plug_rows, px0, py0, x, y):
                lead_edge = (not in_mask(plug_rows, px0, py0, x, y - 1)) or (
                    not in_mask(plug_rows, px0, py0, x - 1, y)
                )
                if lead_edge and (x + y <= cx_plug + py0 + 2):
                    col = stn[6]
                elif x <= cx_plug and y <= py0 + 4:
                    col = stn[5]
                else:
                    col = stn[4]
                put_px(img, x, y, col)
            elif in_mask(plug_rows, px0, py0, x, y - 1):
                put_px(img, x, y, stn[2] if x >= cx_plug else stn[3])
            elif in_mask(plug_rows, px0, py0, x, y - 2):
                put_px(img, x, y, stn[1] if x >= cx_plug else stn[2])

    return img


def draw_labyrinth_ball_cradle():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wd = RAMP["wood"]
    cd = RAMP["cedar"]
    dw = RAMP["darkwood"]
    yl = RAMP["yellow"]
    kur = RAMP["kuro"]

    # Ground contact shadows under the four short wooden legs
    fill_rect(img, 4, 15, 7, 15, kur[0])
    put_px(img, 7, 14, kur[1])
    fill_rect(img, 23, 15, 26, 15, kur[0])
    put_px(img, 26, 14, kur[1])
    fill_rect(img, 28, 13, 30, 13, kur[0])

    # Back-left short leg in shadow
    put_px(img, 7, 12, wd[1])
    put_px(img, 8, 12, wd[0])
    put_px(img, 7, 13, wd[0])
    put_px(img, 8, 13, wd[0])

    # Back-right short leg visible under angled right end
    put_px(img, 28, 10, wd[1])
    put_px(img, 29, 10, wd[0])
    put_px(img, 27, 11, wd[1])
    put_px(img, 28, 11, wd[1])
    put_px(img, 29, 11, wd[0])
    fill_rect(img, 27, 12, 29, 12, wd[0])

    # Front-left short leg (x=3..6, y=12..14)
    fill_rect(img, 3, 12, 3, 14, wd[0])
    fill_rect(img, 6, 12, 6, 14, wd[0])
    fill_rect(img, 3, 14, 6, 14, wd[0])
    fill_rect(img, 4, 12, 4, 13, wd[5])
    fill_rect(img, 5, 12, 5, 13, wd[3])

    # Front-right short leg (x=22..25, y=12..14)
    fill_rect(img, 22, 12, 22, 14, wd[0])
    fill_rect(img, 25, 12, 25, 14, wd[0])
    fill_rect(img, 22, 14, 25, 14, wd[0])
    fill_rect(img, 23, 12, 23, 13, wd[4])
    fill_rect(img, 24, 12, 24, 13, wd[2])

    # Angled 3/4 long wooden trough outline
    fill_rect(img, 3, 1, 29, 1, wd[0])
    for y in (2, 3, 4):
        put_px(img, 2, y, wd[0])
    for y in range(5, 12):
        put_px(img, 1, y, wd[0])
    for y in range(2, 10):
        put_px(img, 30, y, wd[0])
    put_px(img, 29, 10, wd[0])
    fill_rect(img, 2, 11, 28, 11, wd[0])

    # Clean warm cedar top deck (y=2..6) for crisp groove readability
    for y in range(2, 7):
        x_start = 3 if y <= 4 else 2
        x_end = 28 if y <= 3 else 27
        for x in range(x_start, x_end + 1):
            if x == x_start:
                col = cd[6] if y <= 4 else cd[5]
            elif x <= 18:
                col = cd[5]
            else:
                col = cd[4]
            put_px(img, x, y, col)

    # Bright front top rim bevel at y=7
    for x in range(2, 28):
        put_px(img, x, 7, cd[6] if x <= 19 else cd[5])

    # Front vertical wooden apron face (y=8..10, x=2..27) with plank grain and pegs
    for x in range(2, 28):
        put_px(img, x, 8, wd[5] if x <= 16 else wd[4])
        put_px(img, x, 9, wd[4] if x <= 15 else wd[3])
        put_px(img, x, 10, wd[3] if x <= 12 else wd[2])
    for gx in (8, 9, 10, 17, 18, 19):
        put_px(img, gx, 9, wd[3] if gx < 15 else wd[2])
    put_px(img, 4, 9, wd[1])
    put_px(img, 24, 9, wd[1])

    # Shaded right end-face plane (x=28..29) showing 3/4 angled depth
    for y in range(2, 11):
        if y <= 3:
            put_px(img, 29, y, wd[3])
        elif y <= 7:
            put_px(img, 28, y, cd[3] if y == 7 else wd[4])
            put_px(img, 29, y, wd[2])
        else:
            put_px(img, 28, y, wd[2])
            if y <= 9:
                put_px(img, 29, y, wd[1])

    # Winding serpentine groove carved along top surface (x=3..26 across y=2..6)
    groove_cols = [
        (3, 3),
        (4, 3),
        (8, 4),
        (9, 4),
        (10, 5),
        (11, 5),
        (12, 4),
        (13, 3),
        (14, 2),
        (15, 2),
        (16, 2),
        (17, 3),
        (18, 4),
        (19, 5),
        (20, 5),
        (21, 5),
        (22, 4),
        (23, 3),
        (24, 2),
        (25, 2),
        (26, 3),
    ]
    for i in range(len(groove_cols)):
        gx, gy = groove_cols[i]
        put_px(img, gx, gy, wd[1])
        put_px(img, gx, gy + 1, dw[0])
        if gy + 2 <= 6:
            put_px(img, gx, gy + 2, cd[6])

    # Local cast shadow from brass ball inside the carved channel
    put_px(img, 9, 4, dw[0])
    put_px(img, 9, 5, dw[0])
    put_px(img, 8, 5, dw[0])

    # Polished 5x5 round brass ball resting in the groove (x=4..8, y=1..5)
    for bx in (5, 6, 7):
        put_px(img, bx, 1, yl[0])
        put_px(img, bx, 5, yl[0])
    for by in (2, 3, 4):
        put_px(img, 4, by, yl[0])
        put_px(img, 8, by, yl[0])

    put_px(img, 5, 2, yl[5])
    put_px(img, 6, 2, yl[4])
    put_px(img, 7, 2, yl[3])
    put_px(img, 5, 3, yl[4])
    put_px(img, 6, 3, yl[3])
    put_px(img, 7, 3, yl[2])
    put_px(img, 5, 4, yl[3])
    put_px(img, 6, 4, yl[2])
    put_px(img, 7, 4, yl[1])

    return img


def validate_sprite(img, expected_size, label):
    if img.mode != "RGBA":
        raise ValueError(f"{label}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{label}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{label}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{label}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output folder argument")
    target_folder = sys.argv[1]
    os.makedirs(target_folder, exist_ok=True)

    id_first = "fa-socket-puzzle-block"
    id_second = "fa-labyrinth-ball-cradle"

    sprites = [
        (id_first, (32, 32), draw_star_puzzle_block()),
        (id_second, (32, 16), draw_labyrinth_ball_cradle()),
    ]

    for label, expected_size, img in sprites:
        validate_sprite(img, expected_size, label)
        save_path = os.path.join(target_folder, f"{label}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()