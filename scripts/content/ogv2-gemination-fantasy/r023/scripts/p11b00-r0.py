import os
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def pxs(img, coords, color):
    for x, y in coords:
        px(img, x, y, color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def validate_sprite(img, sprite_id, expected_size):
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_mica_book():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pav = PAL["pavement"]
    asp = PAL["asphalt"]
    crm = PAL["cream"]
    strw = PAL["straw"]
    wht = PAL["white"]
    cw = PAL["coolwhite"]

    # 1. Soft opaque contact shadows under rock, mica book, and loose flakes
    hline(img, 2, 23, 14, asp[1])
    hline(img, 4, 21, 14, asp[0])
    px(img, 24, 13, asp[1])
    hline(img, 25, 29, 14, asp[1])
    pxs(img, [(26, 14), (27, 14)], asp[0])
    hline(img, 27, 30, 10, asp[1])

    # 2. Left chunk of grey host rock cradling the spine of the mica book
    draw.polygon([(3, 3), (7, 2), (10, 3), (10, 13), (3, 13), (1, 11), (1, 6)], fill=pav[0])
    # Top 3/4 lit rock plane
    draw.polygon([(2, 6), (3, 4), (7, 3), (9, 4), (8, 7), (2, 7)], fill=pav[3])
    draw.polygon([(3, 4), (6, 3), (7, 5), (3, 6)], fill=pav[4])
    pxs(img, [(4, 4), (5, 3), (6, 3)], pav[5])
    # Front angular rock faces
    draw.polygon([(2, 7), (5, 7), (5, 12), (3, 12), (2, 10)], fill=pav[2])
    draw.polygon([(5, 7), (8, 7), (8, 12), (5, 12)], fill=pav[1])
    pxs(img, [(3, 7), (4, 7)], pav[4])
    pxs(img, [(5, 8), (5, 9), (6, 10)], pav[0])

    # 3. Thick squat 3/4 stack of silver-gold mica sheets ("mica book")
    # Outer silhouette backing of the mica block
    draw.polygon(
        [(8, 2), (9, 1), (22, 1), (24, 3), (24, 10), (21, 13), (8, 13), (8, 2)],
        fill=strw[0],
    )
    hline(img, 9, 22, 1, crm[0])
    pxs(img, [(23, 2), (24, 4)], crm[0])

    # Top sheet surface (y=2..6): smooth silver-gold plane catching a bright highlight
    hline(img, 9, 20, 2, crm[4])
    hline(img, 8, 20, 3, crm[4])
    hline(img, 8, 19, 4, crm[4])
    hline(img, 8, 18, 5, crm[3])

    # Lit top-left bevel of top sheet
    hline(img, 9, 13, 2, crm[5])
    pxs(img, [(8, 3), (8, 4), (8, 5)], crm[5])

    # Diagonal bright specular sheen across the top sheet
    pxs(img, [(10, 2), (11, 3), (12, 4), (13, 5)], crm[6])
    pxs(
        img,
        [
            (11, 2), (12, 2),
            (12, 3), (13, 3), (14, 3),
            (13, 4), (14, 4), (15, 4),
            (14, 5), (15, 5), (16, 5),
        ],
        wht[6],
    )
    pxs(img, [(13, 2), (15, 3), (16, 4), (17, 5)], cw[4])
    pxs(img, [(16, 2), (17, 3), (18, 4)], crm[5])

    # Crisp front-top edge of the top sheet
    hline(img, 8, 18, 6, crm[5])
    px(img, 12, 6, crm[6])
    hline(img, 13, 16, 6, wht[6])
    pxs(img, [(17, 6), (18, 6)], cw[4])

    # Three silvery-gold leaves peeling upward on the right end (x=19..24)
    # Leaf 1 (top leaf peeling up to y=2..5)
    px(img, 19, 5, crm[6])
    pxs(img, [(20, 4), (21, 3), (22, 2)], cw[4])
    pxs(img, [(20, 3), (21, 2)], wht[6])
    px(img, 23, 2, crm[5])
    # Dark separation shadow under Leaf 1
    pxs(img, [(19, 6), (20, 5), (21, 4), (22, 3), (23, 3)], strw[0])

    # Leaf 2 (second thick silvery leaf peeling out at y=4..6)
    pxs(img, [(20, 6), (21, 5), (22, 4), (23, 4)], cw[4])
    px(img, 21, 5, wht[5])
    # Dark separation shadow under Leaf 2
    pxs(img, [(20, 7), (21, 6), (22, 5), (23, 5), (24, 5)], strw[0])

    # Leaf 3 (third thick silvery leaf peeling out at y=6..8)
    pxs(img, [(20, 8), (21, 7), (22, 6), (23, 6)], cw[3])
    px(img, 20, 8, crm[5])
    # Dark separation shadow under Leaf 3
    pxs(img, [(21, 8), (22, 7), (23, 7), (24, 7)], strw[0])

    # Front & right-side "closed book" stack of thin layered silver-gold pages (y=7..12)
    # Cleavage crease 1
    hline(img, 8, 18, 7, strw[0])
    pxs(img, [(10, 7), (11, 7), (12, 7)], strw[1])
    # Page stack layer 2
    hline(img, 8, 19, 8, crm[4])
    hline(img, 10, 15, 8, crm[6])
    px(img, 13, 8, wht[6])
    pxs(img, [(16, 8), (17, 8)], cw[3])
    # Cleavage crease 2
    hline(img, 8, 16, 9, strw[1])
    hline(img, 17, 20, 9, strw[0])
    # Page stack layer 3 + right perspective edge
    hline(img, 9, 20, 10, crm[3])
    hline(img, 10, 14, 10, crm[5])
    pxs(img, [(15, 10), (16, 10)], cw[3])
    pxs(img, [(21, 9), (22, 8), (23, 8)], crm[2])
    # Cleavage crease 3
    hline(img, 9, 15, 11, strw[1])
    hline(img, 16, 20, 11, strw[0])
    pxs(img, [(21, 10), (22, 9), (23, 9)], strw[0])
    # Page stack layer 4 (bottom sheets) + right perspective edge
    hline(img, 9, 16, 12, crm[3])
    hline(img, 10, 13, 12, crm[4])
    hline(img, 17, 20, 12, strw[2])
    pxs(img, [(21, 11), (22, 10), (23, 10)], strw[2])
    # Outer bottom-right outline step
    pxs(img, [(21, 12), (22, 11), (23, 11), (24, 9), (24, 8), (24, 6)], strw[0])

    # Natural rocky grip overlapping the left spine edge of the mica book
    pxs(img, [(7, 5), (8, 5)], pav[3])
    px(img, 8, 6, pav[0])
    pxs(img, [(7, 10), (8, 10)], pav[2])
    px(img, 8, 11, pav[1])
    pxs(img, [(8, 12), (9, 11)], pav[0])

    # 4. Loose shiny silver-gold mica flakes beside the book on the right
    # Foreground flake (x=25..29, y=11..13)
    hline(img, 26, 28, 11, crm[0])
    px(img, 25, 12, crm[0])
    px(img, 26, 12, wht[6])
    px(img, 27, 12, crm[6])
    px(img, 28, 12, cw[3])
    px(img, 29, 12, strw[0])
    hline(img, 25, 28, 13, strw[0])

    # Smaller secondary flake behind it (x=27..30, y=7..9)
    hline(img, 28, 29, 7, crm[0])
    px(img, 27, 8, crm[0])
    px(img, 28, 8, wht[5])
    px(img, 29, 8, crm[5])
    px(img, 30, 8, strw[0])
    hline(img, 28, 29, 9, strw[0])

    return img


def draw_staurolite():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ibu = PAL["ibushi"]
    kur = PAL["kuro"]
    aka = PAL["aka"]
    mpl = PAL["maple"]

    # 1. Soft opaque contact shadow under the grey rock base
    draw.polygon([(6, 28), (25, 28), (27, 29), (23, 30), (8, 30), (4, 29)], fill=kur[1])
    hline(img, 8, 23, 29, kur[0])

    # 2. Low angular grey rock matrix base (3/4 top-down stone slab)
    draw.polygon(
        [
            (6, 14), (11, 13), (20, 13), (25, 14),
            (28, 17), (29, 21), (28, 26), (24, 28),
            (7, 28), (3, 26), (2, 21), (3, 17),
        ],
        fill=ibu[0],
    )

    # Top plane of grey rock matrix (clearly visible upper stone deck)
    draw.polygon(
        [
            (4, 17), (6, 15), (11, 14), (20, 14),
            (25, 15), (27, 17), (28, 20), (22, 21),
            (9, 21), (3, 20),
        ],
        fill=ibu[3],
    )
    # Lit top-left stone shelves
    draw.polygon([(4, 17), (6, 15), (11, 14), (12, 18), (9, 20), (3, 20)], fill=ibu[4])
    draw.polygon([(4, 17), (6, 15), (9, 15), (8, 18), (4, 19)], fill=ibu[5])
    pxs(img, [(5, 16), (6, 15), (7, 15), (8, 15)], ibu[6])
    # Right upper stone shelf facet
    draw.polygon([(21, 15), (25, 15), (27, 17), (24, 18)], fill=ibu[4])
    pxs(img, [(22, 15), (23, 15)], ibu[5])

    # Front craggy cleaved cliff faces of the grey rock base (y=21..27)
    # Left front rock facet
    draw.polygon([(3, 21), (9, 21), (9, 27), (7, 27), (4, 25)], fill=ibu[3])
    hline(img, 4, 8, 21, ibu[5])
    pxs(img, [(3, 20), (4, 20)], ibu[5])
    draw.line([(9, 21), (9, 27)], fill=ibu[1])
    # Center-left front rock facet
    draw.polygon([(10, 21), (15, 21), (15, 27), (10, 27)], fill=ibu[2])
    hline(img, 11, 14, 21, ibu[4])
    draw.line([(12, 22), (10, 25)], fill=ibu[1])
    # Center-right front rock facet
    draw.polygon([(16, 21), (18, 21), (18, 27), (16, 27)], fill=ibu[2])
    draw.polygon([(19, 21), (21, 21), (21, 27), (19, 27)], fill=ibu[1])
    draw.line([(16, 21), (16, 26)], fill=ibu[3])
    # Far-right shaded rock facet
    draw.polygon([(22, 21), (28, 21), (27, 25), (24, 27), (22, 27)], fill=ibu[1])
    pxs(img, [(22, 21), (23, 21), (24, 21)], ibu[2])
    pxs(img, [(25, 25), (26, 25), (27, 24), (24, 26)], ibu[0])

    # Cast shadows of overhanging lower crystal arms onto the grey stone shelf
    draw.polygon([(5, 22), (12, 18), (13, 20), (8, 24), (5, 24)], fill=ibu[1])
    hline(img, 6, 9, 23, ibu[0])
    draw.polygon([(19, 18), (26, 21), (26, 23), (22, 23), (18, 20)], fill=ibu[0])

    # 3. Crystal Prism B (/ diagonal: Front-Left hex tip to Upper-Right hex tip)
    # Outer dark garnet outline of 6-sided hexagonal prism B
    draw.polygon(
        [(3, 20), (5, 17), (22, 2), (25, 2), (27, 4), (27, 7), (24, 9), (9, 22), (6, 23)],
        fill=aka[0],
    )
    # Three visible longitudinal prism facets of Prism B
    # Upper-left lit facet
    draw.polygon([(4, 20), (5, 18), (22, 3), (21, 5)], fill=aka[5])
    # Top flat lit facet
    draw.polygon([(5, 18), (8, 18), (25, 3), (22, 3)], fill=aka[4])
    # Front-right mid red-brown facet
    draw.polygon([(8, 18), (9, 19), (26, 5), (25, 3)], fill=aka[3])
    # Lower-right deep shaded mineral facet
    draw.polygon([(9, 19), (8, 21), (24, 8), (26, 6)], fill=aka[1])
    draw.line([(10, 20), (25, 7)], fill=mpl[1])
    # Sharp longitudinal specular crystal arris ridges along Prism B
    draw.line([(5, 18), (22, 3)], fill=aka[6])
    draw.line([(8, 18), (25, 3)], fill=aka[5])

    # Upper-Right 6-sided hexagonal top terminal face of Prism B
    draw.polygon([(22, 3), (25, 3), (26, 4), (26, 6), (24, 7), (21, 5)], fill=aka[4])
    draw.polygon([(22, 3), (25, 3), (24, 5), (21, 5)], fill=aka[5])
    pxs(img, [(22, 3), (23, 3), (24, 3), (21, 5), (22, 6), (23, 7)], aka[6])
    px(img, 22, 4, aka[7])
    pxs(img, [(24, 7), (25, 6), (26, 6)], aka[2])

    # Front-Left exposed 6-sided hexagonal terminal face of Prism B
    draw.polygon([(5, 18), (8, 18), (9, 19), (8, 21), (6, 22), (4, 20)], fill=aka[2])
    draw.polygon([(5, 18), (8, 18), (7, 20), (4, 20)], fill=aka[3])
    pxs(img, [(4, 20), (4, 19), (5, 18), (6, 18), (7, 18), (8, 18)], aka[6])
    px(img, 5, 18, aka[7])
    px(img, 9, 19, aka[4])
    pxs(img, [(6, 22), (7, 21), (8, 21)], aka[1])

    # 4. Crystal Prism A (\ diagonal: Upper-Left hex tip to Front-Right hex tip)
    # Outer dark garnet outline of 6-sided hexagonal prism A
    draw.polygon(
        [(3, 5), (5, 2), (8, 2), (26, 16), (28, 18), (27, 21), (24, 22), (6, 8)],
        fill=aka[0],
    )
    # Three visible longitudinal prism facets of Prism A
    # Top flat lit facet
    draw.polygon([(6, 3), (8, 3), (26, 17), (23, 17)], fill=aka[5])
    draw.polygon([(16, 11), (18, 11), (26, 17), (23, 17)], fill=aka[4])
    # Upper-front-left lit facet
    draw.polygon([(4, 5), (6, 3), (23, 17), (21, 19)], fill=aka[4])
    # Lower-front-left shaded depth facet
    draw.polygon([(4, 5), (6, 7), (24, 21), (21, 19)], fill=aka[2])
    draw.line([(6, 7), (23, 21)], fill=aka[1])
    # Sharp longitudinal crystal arris ridges along Prism A
    draw.line([(4, 5), (21, 19)], fill=aka[3])
    draw.line([(6, 3), (23, 17)], fill=aka[6])
    pxs(img, [(7, 4), (8, 5), (12, 8), (13, 9)], aka[7])

    # Upper-Left 6-sided hexagonal top terminal face of Prism A
    draw.polygon([(5, 3), (8, 3), (9, 4), (8, 6), (6, 7), (4, 5)], fill=aka[5])
    pxs(img, [(5, 3), (6, 3), (7, 3), (4, 5), (5, 6), (6, 7)], aka[6])
    pxs(img, [(5, 3), (6, 3), (5, 4)], aka[7])
    pxs(img, [(7, 7), (8, 6), (9, 5)], aka[3])

    # Front-Right exposed 6-sided hexagonal terminal face of Prism A
    draw.polygon([(23, 17), (26, 17), (27, 18), (26, 20), (24, 21), (22, 19)], fill=aka[2])
    draw.polygon([(25, 18), (27, 18), (26, 20), (24, 21), (23, 20)], fill=aka[1])
    pxs(img, [(22, 19), (22, 18), (23, 17), (24, 17), (25, 17), (26, 17)], aka[6])
    px(img, 23, 17, aka[7])

    # 5. Interpenetration twin V-seams where the two crystals cross through each other
    # Upper-right re-entrant crystal seam (replace outer dark border with internal mineral crease)
    pxs(img, [(15, 8), (16, 8)], aka[6])
    px(img, 15, 8, aka[7])
    pxs(img, [(16, 9), (17, 10), (18, 11)], aka[2])
    pxs(img, [(17, 9), (18, 10)], aka[4])
    # Lower-left re-entrant crystal seam
    pxs(img, [(12, 13), (13, 14), (14, 15)], aka[1])
    pxs(img, [(11, 14), (12, 15)], aka[5])

    # 6. Foreground grey rock matrix socket gripping the lower root of the X-twin
    draw.polygon([(12, 21), (12, 18), (14, 15), (16, 15), (19, 18), (19, 21)], fill=ibu[0])
    # Lit left stone tooth of central socket
    draw.polygon([(13, 21), (13, 18), (15, 16), (15, 21)], fill=ibu[4])
    pxs(img, [(14, 17), (14, 18), (15, 17)], ibu[5])
    px(img, 15, 16, ibu[6])
    # Shaded right stone tooth of central socket
    draw.polygon([(16, 16), (18, 18), (18, 21), (16, 21)], fill=ibu[2])
    draw.line([(18, 18), (18, 21)], fill=ibu[1])
    # Side rock socket teeth clasping the crystal waist
    px(img, 10, 14, ibu[0])
    pxs(img, [(9, 15), (10, 15)], ibu[5])
    px(img, 21, 14, ibu[0])
    pxs(img, [(21, 15), (22, 15)], ibu[3])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-mica-book", (32, 16), draw_mica_book()),
        ("fa-dwarven-amethyst-alternative-staurolite", (32, 32), draw_staurolite()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()