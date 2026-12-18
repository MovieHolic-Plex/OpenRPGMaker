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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def px(img, x, y, color):
    img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        img.putpixel((x, y), color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        img.putpixel((x, y), color)


def fill_rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            img.putpixel((x, y), color)


def draw_pigment_cake(img, x0, y0, ramp_name, idxs):
    r = RAMP[ramp_name]
    c_deep, c_shade, c_mid, c_hi = r[idxs[0]], r[idxs[1]], r[idxs[2]], r[idxs[3]]
    # 4x3 beveled square cake (foreshortened in 3/4 view) lit from top-left
    px(img, x0, y0, c_hi)
    px(img, x0 + 1, y0, c_hi)
    px(img, x0 + 2, y0, c_mid)
    px(img, x0 + 3, y0, c_shade)

    px(img, x0, y0 + 1, c_hi)
    px(img, x0 + 1, y0 + 1, c_mid)
    px(img, x0 + 2, y0 + 1, c_mid)
    px(img, x0 + 3, y0 + 1, c_shade)

    px(img, x0, y0 + 2, c_shade)
    px(img, x0 + 1, y0 + 2, c_shade)
    px(img, x0 + 2, y0 + 2, c_deep)
    px(img, x0 + 3, y0 + 2, c_deep)


def build_hinged_pigment_chest():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    w = RAMP["wood"]
    dw = RAMP["darkwood"]
    cd = RAMP["cedar"]
    yl = RAMP["yellow"]
    asp = RAMP["asphalt"]

    # Soft opaque ground contact shadow beneath the opened chest
    hline(img, 5, 27, 29, asp[0])
    px(img, 4, 29, asp[1])
    px(img, 28, 29, asp[1])
    hline(img, 7, 26, 30, asp[1])

    # --- UPPER CLAMSHELL HALF (opened lid lying flat, y = 2..12) ---
    hline(img, 4, 27, 2, w[0])
    # Top brass latch tab on outer lid edge
    px(img, 14, 2, yl[0])
    px(img, 15, 2, yl[4])
    px(img, 16, 2, yl[3])
    px(img, 17, 2, yl[0])

    # Top oak rim (y = 3)
    px(img, 3, 3, w[0])
    px(img, 28, 3, w[0])
    hline(img, 4, 14, 3, w[6])
    px(img, 5, 3, cd[6])
    px(img, 6, 3, cd[6])
    px(img, 10, 3, w[5])
    px(img, 15, 3, yl[3])
    px(img, 16, 3, yl[2])
    hline(img, 17, 26, 3, w[5])
    px(img, 22, 3, w[4])
    px(img, 27, 3, w[4])

    # Upper half side walls (y = 4..11)
    vline(img, 2, 4, 11, w[0])
    vline(img, 29, 4, 11, w[0])
    for y in range(4, 12):
        px(img, 3, y, w[6] if y < 9 else w[5])
        px(img, 4, y, w[5] if y < 8 else w[4])
        px(img, 27, y, w[4] if y < 9 else w[3])
        px(img, 28, y, w[3] if y < 8 else w[2])
    px(img, 3, 7, w[5])
    px(img, 28, 6, w[2])

    # Upper recessed tray (x = 5..26, y = 4..11)
    fill_rect(img, 5, 4, 26, 11, dw[1])
    hline(img, 5, 26, 4, dw[0])
    vline(img, 5, 4, 11, dw[0])
    vline(img, 26, 5, 11, dw[2])

    # Wooden compartment dividers inside upper tray
    hline(img, 6, 25, 8, w[3])
    for vx in (10, 15, 16, 21):
        vline(img, vx, 5, 11, w[4] if vx == 15 else w[3])
        px(img, vx, 8, w[4])

    # Upper half inner hinge lip (y = 12)
    px(img, 3, 12, w[0])
    px(img, 28, 12, w[0])
    hline(img, 4, 15, 12, w[4])
    hline(img, 16, 27, 12, w[3])

    # --- HINGE CREASE (y = 13) ---
    px(img, 3, 13, w[0])
    px(img, 28, 13, w[0])
    hline(img, 4, 27, 13, dw[0])

    # --- LOWER CLAMSHELL HALF TOP PLANE (y = 14..23) ---
    px(img, 2, 14, w[0])
    px(img, 29, 14, w[0])
    hline(img, 3, 15, 14, w[5])
    hline(img, 16, 28, 14, w[4])

    # Two brass hinges bridging y = 12..14
    for hx in (7, 22):
        px(img, hx - 1, 13, yl[0])
        px(img, hx + 3, 13, yl[0])
        px(img, hx, 12, yl[0])
        px(img, hx + 1, 12, yl[4])
        px(img, hx + 2, 12, yl[2])
        px(img, hx, 13, yl[5])
        px(img, hx + 1, 13, yl[4])
        px(img, hx + 2, 13, yl[2])
        px(img, hx, 14, yl[0])
        px(img, hx + 1, 14, yl[3])
        px(img, hx + 2, 14, yl[1])

    # Lower half side walls (y = 15..22)
    vline(img, 2, 15, 26, w[0])
    vline(img, 29, 15, 26, w[0])
    for y in range(15, 23):
        px(img, 3, y, w[6] if y < 20 else w[5])
        px(img, 4, y, w[5] if y < 19 else w[4])
        px(img, 27, y, w[4] if y < 20 else w[3])
        px(img, 28, y, w[3] if y < 19 else w[2])
    px(img, 3, 18, cd[6])
    px(img, 28, 17, w[2])

    # Lower recessed tray (x = 5..26, y = 15..22)
    fill_rect(img, 5, 15, 26, 22, dw[1])
    hline(img, 5, 26, 15, dw[0])
    vline(img, 5, 15, 22, dw[0])
    vline(img, 26, 16, 22, dw[2])

    # Wooden compartment dividers inside lower tray
    hline(img, 6, 25, 19, w[3])
    for vx in (10, 15, 16, 21):
        vline(img, vx, 16, 22, w[4] if vx == 15 else w[3])
        px(img, vx, 19, w[4])

    # 16 colorful square pigment cakes across both open halves (4 rows x 4 cols)
    cake_grid = [
        # Upper half row 1 (y = 5)
        [("red", (1, 2, 3, 5)), ("orange", (1, 2, 4, 5)), ("yellow", (1, 3, 4, 5)), ("pink", (1, 2, 4, 5))],
        # Upper half row 2 (y = 9)
        [("brick", (2, 3, 5, 6)), ("cream", (2, 4, 5, 6)), ("foliage", (2, 4, 5, 6)), ("green", (1, 3, 4, 5))],
        # Lower half row 3 (y = 16)
        [("teal", (1, 3, 4, 5)), ("glass", (2, 4, 5, 6)), ("blue", (1, 3, 4, 5)), ("navy", (1, 3, 4, 5))],
        # Lower half row 4 (y = 20)
        [("moss", (1, 3, 4, 5)), ("cedar", (2, 3, 5, 6)), ("maple", (2, 3, 4, 5)), ("straw", (2, 3, 4, 5))],
    ]
    col_xs = [6, 11, 17, 22]
    row_ys = [5, 9, 16, 20]
    for r_idx, ry in enumerate(row_ys):
        for c_idx, cx in enumerate(col_xs):
            ramp_name, shade_idxs = cake_grid[r_idx][c_idx]
            draw_pigment_cake(img, cx, ry, ramp_name, shade_idxs)

    # Front top rim of lower chest (y = 23)
    px(img, 2, 23, w[0])
    px(img, 29, 23, w[0])
    hline(img, 3, 6, 23, cd[6])
    hline(img, 7, 13, 23, w[6])
    hline(img, 18, 25, 23, w[5])
    hline(img, 26, 28, 23, w[4])

    # --- FRONT VERTICAL FACE OF CHEST (y = 24..28) ---
    hline(img, 3, 13, 24, w[2])
    hline(img, 18, 28, 24, w[1])

    # Oak front planks with subtle wood grain and darkwood corner molding
    px(img, 3, 25, dw[3])
    px(img, 4, 25, dw[4])
    hline(img, 5, 12, 25, w[4])
    px(img, 9, 25, w[5])
    hline(img, 19, 26, 25, w[3])
    px(img, 23, 25, w[2])
    px(img, 27, 25, dw[2])
    px(img, 28, 25, dw[1])

    px(img, 3, 26, dw[2])
    px(img, 4, 26, dw[3])
    hline(img, 5, 12, 26, w[3])
    px(img, 7, 26, w[2])
    px(img, 8, 26, w[2])
    hline(img, 19, 26, 26, w[2])
    px(img, 21, 26, w[1])
    px(img, 22, 26, w[1])
    px(img, 27, 26, dw[1])
    px(img, 28, 26, dw[1])

    # Chamfered lower base molding (y = 27..28)
    px(img, 3, 27, w[0])
    px(img, 28, 27, w[0])
    hline(img, 4, 13, 27, w[2])
    hline(img, 18, 27, 27, w[1])
    hline(img, 4, 27, 28, w[0])

    # Brass front clasp / lock plate centered on front face (x = 13..18, y = 23..27)
    px(img, 14, 23, yl[5])
    px(img, 15, 23, yl[5])
    px(img, 16, 23, yl[4])
    px(img, 17, 23, yl[3])
    for y in range(24, 27):
        px(img, 13, y, yl[0])
        px(img, 18, y, yl[0])
    px(img, 14, 24, yl[4])
    px(img, 15, 24, yl[4])
    px(img, 16, 24, yl[3])
    px(img, 17, 24, yl[2])

    px(img, 14, 25, yl[4])
    px(img, 15, 25, yl[0])
    px(img, 16, 25, yl[0])
    px(img, 17, 25, yl[2])

    px(img, 14, 26, yl[3])
    px(img, 15, 26, yl[2])
    px(img, 16, 26, yl[2])
    px(img, 17, 26, yl[1])
    hline(img, 14, 17, 27, yl[0])

    return img


def build_wax_dipped_pear():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    wd = RAMP["wood"]
    fl = RAMP["foliage"]
    rd = RAMP["red"]
    pk = RAMP["pink"]
    asp = RAMP["asphalt"]

    # Opaque ground contact shadow
    px(img, 12, 12, asp[1])
    px(img, 9, 13, asp[0])
    px(img, 10, 13, asp[0])
    px(img, 11, 13, asp[1])
    px(img, 8, 14, asp[1])
    px(img, 9, 14, asp[1])
    px(img, 6, 15, asp[1])
    px(img, 7, 15, asp[1])

    # Curved woody stem at top (y = 0..2)
    px(img, 8, 0, wd[0])
    px(img, 9, 0, wd[4])
    px(img, 7, 1, wd[0])
    px(img, 8, 1, wd[5])
    px(img, 9, 1, wd[1])

    # Top crown & 3/4 top-down stem dimple (y = 2..3)
    px(img, 5, 2, fl[0])
    px(img, 6, 2, fl[0])
    px(img, 7, 2, wd[0])
    px(img, 8, 2, wd[3])
    px(img, 9, 2, fl[0])
    px(img, 10, 2, fl[0])

    row3 = [
        (4, fl[0]), (5, fl[6]), (6, fl[6]), (7, fl[2]),
        (8, fl[1]), (9, fl[4]), (10, fl[3]), (11, fl[0]),
    ]
    for x, c in row3:
        px(img, x, 3, c)

    # Green upper pear half (y = 4..6)
    row4 = [
        (4, fl[0]), (5, fl[6]), (6, fl[5]), (7, fl[5]),
        (8, fl[4]), (9, fl[3]), (10, fl[2]), (11, fl[0]),
    ]
    for x, c in row4:
        px(img, x, 4, c)

    row5 = [
        (3, fl[0]), (4, fl[5]), (5, fl[6]), (6, fl[5]), (7, fl[4]),
        (8, fl[4]), (9, fl[3]), (10, fl[2]), (11, fl[1]), (12, fl[0]),
    ]
    for x, c in row5:
        px(img, x, 5, c)

    row6 = [
        (3, fl[0]), (4, fl[5]), (5, fl[5]), (6, fl[4]), (7, fl[4]),
        (8, fl[3]), (9, fl[3]), (10, fl[2]), (11, fl[1]), (12, fl[0]),
    ]
    for x, c in row6:
        px(img, x, 6, c)

    # Wavy glossy red wax meniscus rim & thick dipped lower belly (y = 7..11)
    row7 = [
        (2, rd[0]), (3, rd[4]), (4, rd[5]), (5, rd[5]), (6, fl[4]), (7, fl[3]),
        (8, rd[4]), (9, rd[3]), (10, rd[3]), (11, rd[2]), (12, rd[1]), (13, rd[0]),
    ]
    for x, c in row7:
        px(img, x, 7, c)

    row8 = [
        (2, rd[0]), (3, rd[4]), (4, pk[5]), (5, pk[5]), (6, rd[5]), (7, rd[4]),
        (8, rd[3]), (9, rd[3]), (10, rd[2]), (11, rd[2]), (12, rd[1]), (13, rd[0]),
    ]
    for x, c in row8:
        px(img, x, 8, c)

    row9 = [
        (2, rd[0]), (3, rd[3]), (4, pk[5]), (5, rd[4]), (6, rd[4]), (7, rd[3]),
        (8, rd[3]), (9, rd[2]), (10, rd[2]), (11, rd[1]), (12, rd[1]), (13, rd[0]),
    ]
    for x, c in row9:
        px(img, x, 9, c)

    row10 = [
        (2, rd[0]), (3, rd[3]), (4, rd[4]), (5, rd[4]), (6, rd[3]), (7, rd[3]),
        (8, rd[2]), (9, rd[2]), (10, rd[1]), (11, rd[1]), (12, rd[1]), (13, rd[0]),
    ]
    for x, c in row10:
        px(img, x, 10, c)

    row11 = [
        (3, rd[0]), (4, rd[2]), (5, rd[3]), (6, rd[4]), (7, rd[2]),
        (8, rd[2]), (9, rd[1]), (10, rd[1]), (11, rd[1]), (12, rd[0]),
    ]
    for x, c in row11:
        px(img, x, 11, c)

    # Pear base & hanging glossy wax teardrop drip (y = 12..14)
    row12 = [
        (4, rd[0]), (5, rd[3]), (6, rd[4]), (7, rd[2]),
        (8, rd[0]), (9, rd[0]), (10, rd[0]), (11, rd[0]),
    ]
    for x, c in row12:
        px(img, x, 12, c)

    row13 = [
        (4, rd[0]), (5, rd[5]), (6, rd[3]), (7, rd[1]), (8, rd[0]),
    ]
    for x, c in row13:
        px(img, x, 13, c)

    px(img, 5, 14, rd[0])
    px(img, 6, 14, rd[0])
    px(img, 7, 14, rd[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hinged-pigment-chest", (32, 32), build_hinged_pigment_chest()),
        ("fa-wax-dipped-pear", (16, 16), build_wax_dipped_pear()),
    ]
    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()