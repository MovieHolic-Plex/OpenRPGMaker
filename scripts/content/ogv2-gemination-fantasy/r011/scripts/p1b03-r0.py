import os
import sys
from PIL import Image

PALETTE = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": [
        "#3a3452",
        "#544c68",
        "#706a80",
        "#908a94",
        "#b0aaa6",
        "#cdc8ba",
        "#e6e2d0",
    ],
    "pavement": [
        "#2a2640",
        "#403a56",
        "#5a546c",
        "#767084",
        "#948e98",
        "#b2aca8",
        "#cec8bc",
    ],
    "asphalt": [
        "#1c1a2c",
        "#2a2838",
        "#3a3848",
        "#4c4a5a",
        "#615f6e",
        "#787684",
    ],
    "steel": [
        "#1c1c2c",
        "#30303f",
        "#484a58",
        "#646874",
        "#848a92",
        "#a8aeb0",
        "#cdd2d0",
    ],
    "tile": [
        "#1e2440",
        "#2c3858",
        "#3e5070",
        "#546a88",
        "#7088a0",
        "#92a8b8",
        "#b8c8d0",
    ],
    "glass": [
        "#0e1630",
        "#162a4a",
        "#224868",
        "#346a86",
        "#5490a8",
        "#86b8c8",
        "#c4e0e4",
    ],
    "white": [
        "#6e6a84",
        "#9490a4",
        "#b4b0be",
        "#d0ccd4",
        "#e4e0e2",
        "#f2eeea",
        "#fcfaf4",
    ],
    "coolwhite": [
        "#5c6480",
        "#8088a0",
        "#a4acbe",
        "#c4cad6",
        "#dde2e8",
        "#eef2f2",
    ],
    "cream": [
        "#5e4f5c",
        "#857466",
        "#ab9a78",
        "#cdbd92",
        "#e4d6a8",
        "#f2e8c4",
        "#faf3dc",
    ],
    "kinari": [
        "#6e5a6a",
        "#94808a",
        "#b8a49e",
        "#d6c4b4",
        "#ecd6c6",
        "#f6ead8",
    ],
    "stone": [
        "#2b203f",
        "#4a3a52",
        "#6d6363",
        "#928484",
        "#aa9a94",
        "#c4b8ac",
        "#dcd4c4",
    ],
    "flagstone": [
        "#2a2a30",
        "#44443e",
        "#605f52",
        "#7e7c68",
        "#9c9a82",
        "#bab8a0",
    ],
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
    ],
    "cedar": [
        "#3b2634",
        "#5a3b38",
        "#7a543e",
        "#9a7048",
        "#b88e5c",
        "#d2ac78",
        "#e6c898",
    ],
    "darkwood": [
        "#140c14",
        "#22141c",
        "#331e22",
        "#462a28",
        "#5c3a30",
        "#744e3c",
    ],
    "floorwood": [
        "#3c1e24",
        "#5c3020",
        "#804818",
        "#a4662c",
        "#c48a48",
        "#dcb070",
    ],
    "rooftile": [
        "#2b203f",
        "#562945",
        "#7a3440",
        "#a04a38",
        "#c67832",
        "#e0a04c",
        "#ecdb95",
    ],
    "brick": [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#a8503e",
        "#c47452",
        "#dc9c74",
    ],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": [
        "#4a2028",
        "#783420",
        "#a85420",
        "#d07a2c",
        "#e8a448",
        "#f6cc7c",
    ],
    "yellow": [
        "#4a3020",
        "#7a5420",
        "#aa8024",
        "#d4ac38",
        "#ecd060",
        "#f8eca0",
    ],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": [
        "#2a2838",
        "#3a3848",
        "#434151",
        "#4c4a5a",
        "#565464",
        "#615f6e",
    ],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": [
        "#1b1a33",
        "#2a2c4a",
        "#3b4263",
        "#51597c",
        "#6a7592",
        "#8a94a8",
        "#adb3ba",
        "#d2d2cc",
    ],
    "ibushi": [
        "#1f1c2e",
        "#302e42",
        "#464558",
        "#5f5f70",
        "#7c7d88",
        "#9c9ca0",
        "#bdbcb6",
        "#dcd9cc",
    ],
    "kuro": [
        "#14121f",
        "#201e30",
        "#2f2e42",
        "#414257",
        "#575a6c",
        "#727685",
        "#949aa2",
        "#b9bdbc",
    ],
    "cha": [
        "#24142a",
        "#3d1f30",
        "#5a2e33",
        "#77423a",
        "#95593f",
        "#b47a4c",
        "#d0a068",
        "#e8c890",
    ],
    "midori": [
        "#12222c",
        "#1c3638",
        "#2a4e48",
        "#3d6a5a",
        "#588868",
        "#7ea67e",
        "#a8c49a",
        "#d0dcb8",
    ],
    "aka": [
        "#2b1430",
        "#4a1c34",
        "#6e2a36",
        "#8e3c38",
        "#ac5640",
        "#c87850",
        "#e0a070",
        "#f0cc9c",
    ],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
R = {}
for name, hexes in PALETTE.items():
    R[name] = [hex_to_rgba(h) for h in hexes]
    for h in hexes:
        rgba = hex_to_rgba(h)
        ALLOWED_RGB.add(rgba[:3])


def build_grid_sprite(rows, legend):
    h = len(rows)
    w = len(rows[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != {w}")
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = legend[ch]
    return img


def make_feast_pie():
    legend = {
        "k": R["ink"][0],
        "s": R["steel"][0],
        "S": R["steel"][1],
        "m": R["steel"][3],
        "M": R["steel"][4],
        "l": R["steel"][5],
        "L": R["steel"][6],
        "c": R["cha"][0],
        "C": R["cha"][1],
        "d": R["cha"][2],
        "p": R["cha"][3],
        "P": R["cha"][4],
        "g": R["cha"][5],
        "G": R["cha"][6],
        "H": R["cha"][7],
        "o": R["orange"][1],
        "O": R["orange"][3],
        "y": R["yellow"][4],
        "Y": R["yellow"][5],
        "f": R["foliage"][0],
        "F": R["foliage"][3],
        "n": R["foliage"][5],
        "r": R["red"][1],
        "R": R["red"][4],
    }

    rows = [
        "....cccc........................",
        "...cGHHGc..............cc.......",
        "..oOcGkcGc............cGCc......",
        ".oYO.ccGGc...........cGHHGc.....",
        "..cc..cGGc..ccccccc.cGGHHGGc....",
        "......cGHc.cGHHHHHHccGHHGGGc....",
        "......cGGccHHHHHHHHHGGHGGPPc....",
        ".....cGHHGHHHHHHHHHHGHGGPdc.....",
        "....cGHHGcGHHGGcGHHGGcGPdc......",
        "....cGHGcGGHHGccGGHGccPPpc......",
        "...cGGHGccccGccccGGcccPppc......",
        "..sMLcGGGHGGcGHHGccGHGPdcMs.....",
        ".sLMLcGPPGGGccGGGccGGPPdcmSs....",
        ".sSmlccdpPPPcccccccdppdccmSs....",
        "..ssSMLMmmmmmmmmmmmmmmmMSss.....",
        "...kkkkkkkkkkkkkkkkkkkkkkkk.....",
    ]
    return build_grid_sprite(rows, legend)


def make_brocade_hassock():
    legend = {
        "k": R["ink"][0],
        "p": R["pink"][0],
        "P": R["pink"][1],
        "m": R["pink"][2],
        "M": R["pink"][3],
        "l": R["pink"][4],
        "L": R["pink"][5],
        "y": R["yellow"][0],
        "Y": R["yellow"][1],
        "g": R["yellow"][2],
        "G": R["yellow"][3],
        "b": R["yellow"][4],
        "B": R["yellow"][5],
        "w": R["wood"][0],
        "W": R["wood"][2],
    }

    rows = [
        "...pppppppppp...",
        "..pMlmMlmMlmp...",
        ".pMlLmlLmlLmPp..",
        ".pmLmMpBBpmMmp..",
        ".pMlmpBGgbpMmp..",
        ".pmlLmpggpMmPp..",
        ".pPmMmmppmmPPp..",
        ".pybggggggggyp..",
        ".yBbpMlmlmPpgYy.",
        "yBGypmMlmMPpyGYy",
        "yBbpPMmMmMMPpgYy",
        "ybgypPPPPPPPpygy",
        "yYy.pPppppPPp.yY",
        ".y..wWpppppWw..y",
        "...kkkkkkkkkkk..",
        "....kkkkkkkkk...",
    ]
    return build_grid_sprite(rows, legend)


def draw_skittle(img, cx, by, h):
    px = img.load()
    w_img, h_img = img.size

    def set_px(x, y, col):
        if 0 <= x < w_img and 0 <= y < h_img:
            px[x, y] = col

    c_out = R["cream"][0]
    c_sh2 = R["cream"][1]
    c_sh1 = R["cream"][2]
    c_mid = R["cream"][4]
    c_lit = R["cream"][5]
    c_hi = R["cream"][6]

    r_out = R["red"][0]
    r_sh = R["red"][1]
    r_mid = R["red"][3]
    r_lit = R["red"][4]
    r_hi = R["red"][5]

    for sx in range(cx - 3, cx + 4):
        set_px(sx, by + 1, R["ink"][0])
    for sx in range(cx - 2, cx + 3):
        if by + 2 < h_img:
            set_px(sx, by + 2, R["ink"][0])

    ty = by - h + 1

    if h == 13:
        widths = [2, 3, 3, 2, 2, 3, 4, 4, 4, 4, 4, 3, 2]
        neck_rows = {3, 4}
    elif h == 14:
        widths = [2, 3, 3, 2, 2, 3, 4, 4, 4, 4, 4, 4, 3, 2]
        neck_rows = {3, 4}
    else:
        widths = [2, 3, 3, 2, 2, 3, 4, 4, 4, 4, 4, 4, 4, 3, 2]
        neck_rows = {3, 4}

    for i, rw in enumerate(widths):
        y = ty + i
        x0 = cx - rw
        x1 = cx + rw - 1
        is_top = i == 0
        is_bot = i == len(widths) - 1
        is_neck = i in neck_rows

        for x in range(x0, x1 + 1):
            dx = x - cx
            if is_top or is_bot or x == x0 or x == x1:
                set_px(x, y, r_out if is_neck else c_out)
            else:
                if is_neck:
                    if dx <= -1:
                        set_px(x, y, r_hi if dx == -1 else r_lit)
                    elif dx == 0:
                        set_px(x, y, r_mid)
                    else:
                        set_px(x, y, r_sh)
                else:
                    if i in (1, 2):
                        if i == 1 and dx in (-1, 0):
                            set_px(x, y, c_hi)
                        elif dx < 0:
                            set_px(x, y, c_lit)
                        elif dx == 0:
                            set_px(x, y, c_mid)
                        else:
                            set_px(x, y, c_sh1)
                    elif i in (5, 6):
                        if dx <= -1:
                            set_px(x, y, c_hi if dx == -1 else c_lit)
                        elif dx == 0:
                            set_px(x, y, c_lit)
                        elif dx == 1:
                            set_px(x, y, c_mid)
                        else:
                            set_px(x, y, c_sh1)
                    elif i >= len(widths) - 3:
                        if dx < 0:
                            set_px(x, y, c_mid)
                        elif dx == 0:
                            set_px(x, y, c_sh1)
                        else:
                            set_px(x, y, c_sh2)
                    else:
                        if dx == -2:
                            set_px(x, y, c_lit)
                        elif dx == -1:
                            set_px(x, y, c_hi if i in (7, 8) else c_lit)
                        elif dx == 0:
                            set_px(x, y, c_mid)
                        elif dx == 1:
                            set_px(x, y, c_sh1)
                        else:
                            set_px(x, y, c_sh2)


def draw_wooden_ball(img, x0, y0):
    px = img.load()
    w0 = R["darkwood"][0]
    w1 = R["darkwood"][1]
    w2 = R["darkwood"][2]
    w3 = R["darkwood"][3]
    w4 = R["darkwood"][4]
    w5 = R["darkwood"][5]
    k = R["ink"][0]

    ball_legend = {
        "k": k,
        "0": w0,
        "1": w1,
        "2": w2,
        "3": w3,
        "4": w4,
        "5": w5,
    }
    ball_rows = [
        "..000000..",
        ".03455320.",
        "0355144310",
        "0454314320",
        "0443333210",
        "0333222110",
        "0222111100",
        ".0111100k.",
        "..00000kk.",
        "...kkkkk..",
    ]
    for dy, row in enumerate(ball_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                px[x0 + dx, y0 + dy] = ball_legend[ch]


def make_bowling_skittles():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Row 3 (back row: 3 skittles, staggered heights)
    draw_skittle(img, cx=7, by=15, h=14)
    draw_skittle(img, cx=16, by=14, h=13)
    draw_skittle(img, cx=25, by=15, h=14)

    # Row 2 (middle row: 2 skittles)
    draw_skittle(img, cx=11, by=20, h=14)
    draw_skittle(img, cx=21, by=21, h=15)

    # Row 1 (front apex skittle)
    draw_skittle(img, cx=15, by=26, h=15)

    # Heavy dark wooden ball resting in front
    draw_wooden_ball(img, x0=19, y0=21)

    return img


def verify_sprite(img, expected_size, name):
    if img.size != expected_size:
        raise ValueError(
            f"{name}: size {img.size} != expected {expected_size}"
        )
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"{name}: invalid alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-feast-pie": (make_feast_pie(), (32, 16)),
        "fa-bowling-skittles": (make_bowling_skittles(), (32, 32)),
        "fa-brocade-hassock": (make_brocade-hassock() if False else make_brocade_hassock(), (16, 16)),
    }

    for sprite_id, (img, size) in sprites.items():
        verify_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()