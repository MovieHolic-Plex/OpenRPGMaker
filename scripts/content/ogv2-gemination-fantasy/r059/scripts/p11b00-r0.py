import os
import sys
from PIL import Image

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_copper_crescent_bread_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cop = PAL["orange"]
    stl = PAL["steel"]
    dwd = PAL["darkwood"]
    wd = PAL["wood"]
    ced = PAL["cedar"]
    yel = PAL["yellow"]
    crm = PAL["cream"]
    asp = PAL["asphalt"]
    ink = PAL["ink"]

    # Contact shadow under feet and base (opaque dark shades)
    hline(img, 5, 26, 30, asp[1])
    hline(img, 3, 28, 29, asp[0])
    hline(img, 4, 27, 28, ink[0])

    # Short copper feet (left x=4..7, right x=24..27, y=27..29)
    rect(img, 4, 27, 7, 29, cop[0])
    vline(img, 5, 27, 28, cop[3])
    vline(img, 6, 27, 28, cop[2])

    rect(img, 24, 27, 27, 29, cop[0])
    vline(img, 25, 27, 28, cop[2])
    vline(img, 26, 27, 28, cop[1])

    # Rounded barrel roll-top bread bin silhouette in copper[0]
    hline(img, 6, 25, 3, cop[0])
    hline(img, 4, 27, 4, cop[0])
    hline(img, 3, 28, 5, cop[0])
    hline(img, 3, 28, 6, cop[0])
    rect(img, 2, 7, 29, 26, cop[0])
    hline(img, 3, 28, 27, cop[0])

    # Left arched end-cap cheek (top-left lit)
    vline(img, 4, 5, 13, cop[4])
    vline(img, 4, 14, 23, cop[3])
    vline(img, 4, 24, 26, cop[2])
    vline(img, 3, 7, 15, cop[4])
    vline(img, 3, 16, 22, cop[3])
    vline(img, 3, 23, 26, cop[2])
    px(img, 4, 6, cop[5])
    px(img, 3, 9, cop[5])
    px(img, 4, 17, cop[4])

    # Right arched end-cap cheek (shaded right side)
    vline(img, 27, 5, 12, cop[3])
    vline(img, 27, 13, 21, cop[2])
    vline(img, 27, 22, 26, cop[1])
    vline(img, 28, 7, 14, cop[2])
    vline(img, 28, 15, 26, cop[1])
    px(img, 27, 8, cop[2])
    px(img, 28, 19, cop[0])

    # Top stationary rounded copper hood (3/4 top plane, y=4..9, x=5..26)
    hline(img, 6, 17, 4, cop[3])
    hline(img, 18, 25, 4, cop[2])

    hline(img, 5, 16, 5, cop[4])
    hline(img, 17, 23, 5, cop[3])
    hline(img, 24, 26, 5, cop[2])

    for y in (6, 7):
        hline(img, 5, 15, y, cop[4])
        hline(img, 16, 23, y, cop[3])
        hline(img, 24, 26, y, cop[2])

    # Hammered copper dimples across top dome
    for hx, hy in [(6, 6), (7, 6), (10, 6), (11, 7), (14, 6), (8, 7), (17, 6)]:
        px(img, hx, hy, cop[5])
    for sx, sy in [(8, 6), (12, 6), (15, 7), (19, 6), (22, 7)]:
        px(img, sx, sy, cop[2] if sx >= 19 else cop[3])
    px(img, 25, 7, cop[1])

    hline(img, 5, 15, 8, cop[3])
    hline(img, 16, 23, 8, cop[2])
    hline(img, 24, 26, 8, cop[1])

    # Hood overhang groove above half-open roll-top tambour lid
    hline(img, 5, 19, 9, cop[1])
    hline(img, 20, 26, 9, cop[0])

    # Half-open slatted roll-top lid (y=10..14, x=5..26)
    vline(img, 5, 10, 14, cop[1])
    vline(img, 26, 10, 14, cop[0])

    # Tambour slat 1
    hline(img, 6, 14, 10, cop[4])
    hline(img, 15, 21, 10, cop[3])
    hline(img, 22, 25, 10, cop[2])
    px(img, 8, 10, cop[5])
    px(img, 12, 10, cop[5])
    hline(img, 6, 15, 11, cop[2])
    hline(img, 16, 25, 11, cop[1])

    # Tambour slat 2
    hline(img, 6, 14, 12, cop[4])
    hline(img, 15, 21, 12, cop[3])
    hline(img, 22, 25, 12, cop[2])
    px(img, 10, 12, cop[5])

    # Lid lower handle bar & bottom rim
    hline(img, 6, 13, 13, cop[4])
    hline(img, 7, 10, 13, cop[5])
    hline(img, 14, 20, 13, cop[3])
    hline(img, 21, 25, 13, cop[2])
    hline(img, 5, 26, 14, cop[0])

    # Single small steel knob centered on the half-open roll-top lid
    px(img, 15, 12, stl[6])
    px(img, 16, 12, stl[4])
    px(img, 15, 13, stl[3])
    px(img, 16, 13, stl[1])
    px(img, 15, 14, stl[0])
    px(img, 16, 14, stl[0])
    px(img, 17, 13, cop[1])

    # Open bread compartment interior (x=5..26, y=15..23)
    vline(img, 5, 15, 23, cop[0])
    vline(img, 26, 15, 23, cop[0])

    # Deep interior shadow and wooden bread-board floor
    hline(img, 6, 25, 15, dwd[0])
    rect(img, 6, 16, 25, 18, dwd[1])
    rect(img, 6, 16, 7, 18, dwd[2])
    hline(img, 6, 25, 19, wd[1])
    px(img, 6, 19, dwd[2])
    rect(img, 6, 20, 20, 21, wd[2])
    rect(img, 21, 20, 25, 21, wd[1])
    rect(img, 6, 22, 18, 23, wd[3])
    rect(img, 19, 22, 25, 23, wd[2])
    hline(img, 21, 24, 22, wd[3])

    # Single flaky crescent-shaped loaf resting asymmetrically in 3/4 view
    loaf_map = {
        "o": yel[0],
        "d": ced[2],
        "b": yel[2],
        "g": yel[3],
        "y": yel[4],
        "h": crm[5],
    }
    loaf_rows = [
        (16, "...ooooo......."),
        (17, ".oogygyo......."),
        (18, "ogyhdboo......."),
        (19, "oghygo.....oo.."),
        (20, "odgydgo...ogyo."),
        (21, ".obghydgoodybo."),
        (22, "..obgydgygdbo.."),
        (23, "...ooooooooo..."),
    ]
    for ry, row in loaf_rows:
        for idx, ch in enumerate(row):
            if ch in loaf_map:
                px(img, 8 + idx, ry, loaf_map[ch])

    # Subtle loaf contact shadow on wooden interior tray
    px(img, 10, 23, wd[0])
    px(img, 20, 23, wd[0])
    px(img, 21, 22, wd[0])

    # Front copper tray sill & hammered lower apron (y=24..26)
    hline(img, 5, 13, 24, cop[4])
    hline(img, 6, 8, 24, cop[5])
    hline(img, 14, 21, 24, cop[3])
    hline(img, 22, 26, 24, cop[2])

    hline(img, 5, 13, 25, cop[3])
    hline(img, 14, 21, 25, cop[2])
    hline(img, 22, 26, 25, cop[1])
    px(img, 7, 25, cop[4])
    px(img, 8, 25, cop[2])
    px(img, 12, 25, cop[4])
    px(img, 18, 25, cop[3])
    px(img, 19, 25, cop[1])

    hline(img, 4, 12, 26, cop[2])
    hline(img, 13, 26, 26, cop[1])

    return img


def draw_square_parcel(img, x0, y0, shade_bias=0):
    crm = PAL["cream"]
    stw = PAL["straw"]
    red = PAL["red"]

    # 10x10 square paper parcel in 3/4 view: flat top y0..y0+3 (4px), front face y0+4..y0+9 (6px)
    # Outer material-matched outlines (no black)
    hline(img, x0, x0 + 9, y0, crm[0])
    hline(img, x0, x0 + 9, y0 + 9, stw[0])
    vline(img, x0, y0, y0 + 4, crm[0])
    vline(img, x0, y0 + 5, y0 + 9, stw[0])
    vline(img, x0 + 9, y0, y0 + 9, stw[0])

    if shade_bias == 0:
        top_hi, top_base, top_sh = crm[6], crm[5], crm[4]
        fold_l, fold_m, fold_r = crm[6], crm[5], crm[4]
        fr_ul, fr_ll = crm[4], crm[3]
        fr_ur, fr_lr, fr_edge = crm[3], crm[2], crm[2]
        crease_l, crease_r = crm[2], crm[1]
    else:
        top_hi, top_base, top_sh = crm[5], crm[4], crm[3]
        fold_l, fold_m, fold_r = crm[5], crm[4], crm[3]
        fr_ul, fr_ll = crm[3], crm[2]
        fr_ur, fr_lr, fr_edge = crm[2], crm[1], crm[1]
        crease_l, crease_r = crm[1], crm[0]

    # Flat top plane (dy = 1..3)
    rect(img, x0 + 1, y0 + 1, x0 + 8, y0 + 3, top_base)
    rect(img, x0 + 1, y0 + 1, x0 + 3, y0 + 2, top_hi)
    rect(img, x0 + 7, y0 + 2, x0 + 8, y0 + 3, top_sh)

    # Crisp horizontal 3/4 front-top fold (dy = 4)
    hline(img, x0 + 1, x0 + 3, y0 + 4, fold_l)
    hline(img, x0 + 4, x0 + 7, y0 + 4, fold_m)
    px(img, x0 + 8, y0 + 4, fold_r)

    # Square paper front face (dy = 5..8)
    rect(img, x0 + 1, y0 + 5, x0 + 3, y0 + 6, fr_ul)
    rect(img, x0 + 1, y0 + 7, x0 + 3, y0 + 8, fr_ll)
    rect(img, x0 + 5, y0 + 5, x0 + 7, y0 + 6, fr_ur)
    rect(img, x0 + 5, y0 + 7, x0 + 7, y0 + 8, fr_lr)
    vline(img, x0 + 8, y0 + 5, y0 + 8, fr_edge)

    # Subtle folded paper envelope corner creases
    px(img, x0 + 2, y0 + 7, crease_l)
    px(img, x0 + 6, y0 + 7, crease_r)

    # Red string cross-tied neatly over the flat top and down front
    # Horizontal string across flat top (dy = 2)
    px(img, x0, y0 + 2, red[0])
    hline(img, x0 + 1, x0 + 5, y0 + 2, red[3])
    hline(img, x0 + 6, x0 + 8, y0 + 2, red[2])
    px(img, x0 + 9, y0 + 2, red[0])

    # Vertical string front-to-back (dx = 4)
    px(img, x0 + 4, y0, red[0])
    px(img, x0 + 4, y0 + 1, red[3])
    px(img, x0 + 4, y0 + 2, red[4])  # string knot highlight on flat top
    px(img, x0 + 5, y0 + 2, red[4])
    px(img, x0 + 4, y0 + 3, red[3])
    px(img, x0 + 4, y0 + 4, red[4])  # string wrapping front-top crease
    px(img, x0 + 4, y0 + 5, red[3])
    px(img, x0 + 4, y0 + 6, red[2])
    px(img, x0 + 4, y0 + 7, red[2])
    px(img, x0 + 4, y0 + 8, red[1])
    px(img, x0 + 4, y0 + 9, red[0])


def draw_saffron_parcel_pyramid():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    crm = PAL["cream"]
    red = PAL["red"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    asp = PAL["asphalt"]
    ink = PAL["ink"]

    # Contact shadow hugging stepped 3-parcel base (opaque dark shades)
    hline(img, 3, 28, 29, asp[0])
    hline(img, 4, 27, 28, ink[0])
    hline(img, 11, 20, 30, asp[1])
    hline(img, 12, 19, 30, asp[0])

    # Tier 1 (Bottom row: 3 square parcels; center stepped 1px forward for 3D volume)
    draw_square_parcel(img, 2, 19, shade_bias=0)
    draw_square_parcel(img, 20, 19, shade_bias=1)
    draw_square_parcel(img, 11, 20, shade_bias=0)

    # Cast shadow from Bottom-Center onto Bottom-Right's inner edge
    vline(img, 21, 23, 27, crm[1])

    # Cast shadows from Middle tier onto exposed flat tops of Bottom tier
    hline(img, 6, 10, 22, crm[3])
    hline(img, 21, 25, 22, crm[2])
    for sx in (12, 13, 14, 16, 17, 18, 19):
        px(img, sx, 22, crm[3])

    # Tier 2 (Middle row: 2 square parcels centered above bottom tier)
    draw_square_parcel(img, 6, 12, shade_bias=0)
    draw_square_parcel(img, 16, 12, shade_bias=1)

    # Cast shadows from Top parcel onto exposed flat tops of Middle tier
    hline(img, 11, 14, 15, crm[3])
    hline(img, 17, 19, 15, crm[2])

    # Tier 3 (Apex: 1 flat-topped square parcel centered on top)
    draw_square_parcel(img, 11, 5, shade_bias=0)

    # Loose red saffron threads resting on the flat top of the apex parcel (no protruding ears)
    px(img, 14, 6, yel[5])
    px(img, 16, 8, yel[4])
    px(img, 13, 6, red[3])
    px(img, 14, 7, red[4])
    px(img, 16, 7, org[3])
    px(img, 17, 6, red[4])
    px(img, 18, 6, red[2])
    px(img, 14, 8, red[2])
    px(img, 17, 8, red[3])
    px(img, 17, 9, red[2])  # single delicate stigma tip draping over front-top edge

    # A couple stray red saffron threads on Middle-Left's exposed flat top
    px(img, 7, 14, yel[4])
    px(img, 8, 13, red[3])
    px(img, 9, 14, red[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-copper-crescent-bread-bin": draw_copper_crescent_bread_bin(),
        "fa-saffron-parcel-pyramid": draw_saffron_parcel_pyramid(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()