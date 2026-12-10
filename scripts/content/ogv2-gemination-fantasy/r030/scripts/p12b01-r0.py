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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {w}x{h}")
    img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_dungeon_wedge_heel() -> Image.Image:
    """32x16: Long iron puzzle block on a flat runner, 3 blunt square teeth along back, broad arrow-shaped nose."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    st = PAL["steel"]
    ch = PAL["cha"]
    ink = PAL["ink"]

    # 1. Opaque contact shadow beneath the flat runner (y=15)
    px(img, 2, 15, ink[1])
    hline(img, 3, 27, 15, ink[0])
    px(img, 28, 15, ink[1])

    # 2. Flat runner base plate / sled rail (x=1..30, y=10..14) in warm dark bronze/wrought metal (cha)
    # Left protruding runner tail
    px(img, 1, 10, ch[0])
    vline(img, 1, 11, 14, ch[0])
    px(img, 2, 11, ch[5])

    # Right protruding runner plate & beveled sled nose under the overhanging arrow tip
    hline(img, 27, 30, 10, ch[0])
    hline(img, 25, 29, 11, ch[4])
    px(img, 28, 11, ch[5])
    px(img, 29, 11, ch[6])
    px(img, 30, 11, ch[0])

    # Runner horizontal top deck strip visible along front of the iron block (y=11..12)
    hline(img, 3, 20, 11, ch[3])  # recessed shadow right against iron block base
    hline(img, 25, 27, 11, ch[2])  # cast shadow under arrow overhang

    # Bright front top bevel edge of the flat runner (y=12)
    hline(img, 2, 13, 12, ch[6])
    hline(img, 14, 20, 12, ch[5])
    hline(img, 23, 24, 12, ch[3])
    hline(img, 25, 29, 12, ch[5])
    px(img, 30, 12, ch[0])

    # Front vertical thickness of the flat runner (y=13) with mechanical rivets
    hline(img, 2, 14, 13, ch[4])
    hline(img, 15, 27, 13, ch[3])
    px(img, 28, 13, ch[2])
    px(img, 29, 13, ch[0])
    for rx in (5, 11, 17, 26):
        px(img, rx, 13, ch[1])

    # Bottom outline of the flat runner (y=14)
    hline(img, 1, 28, 14, ch[0])

    # 3. Main long iron puzzle block shaft (x=2..20, y=3..10)
    vline(img, 2, 3, 10, st[0])  # left heel outline
    hline(img, 2, 20, 3, st[0])  # back outline along top spine

    # Top horizontal plane of iron block shaft (y=4..6)
    hline(img, 3, 19, 4, st[4])
    hline(img, 3, 12, 5, st[5])
    hline(img, 13, 19, 5, st[4])
    # Bright 3/4 front-top lip of the block shaft (y=6)
    hline(img, 3, 14, 6, st[6])
    hline(img, 15, 19, 6, st[5])

    # Front vertical face of iron block shaft (y=7..9) with machined puzzle grooves & rivets
    hline(img, 3, 7, 7, st[4])
    hline(img, 8, 19, 7, st[3])
    hline(img, 3, 9, 8, st[3])
    hline(img, 10, 19, 8, st[2])
    hline(img, 3, 19, 9, st[1])
    hline(img, 2, 19, 10, st[0])  # bottom outline resting on runner

    # Vertical puzzle lock seams & steel rivets on shaft face
    for gx in (8, 14):
        px(img, gx, 7, st[1])
        px(img, gx, 8, st[1])
        px(img, gx + 1, 7, st[4])
        px(img, gx + 1, 8, st[3])
    px(img, 5, 8, st[5])
    px(img, 11, 8, st[5])
    px(img, 17, 8, st[4])

    # 4. Three blunt square teeth rising cleanly along the back (x=3..6, 9..12, 15..18, y=0..4)
    for tx in (3, 9, 15):
        # Blunt square top outline
        hline(img, tx, tx + 3, 0, st[0])
        # Tooth 3/4 top horizontal plane (2px deep: y=1..2)
        px(img, tx, 1, st[0])
        px(img, tx + 1, 1, st[5])
        px(img, tx + 2, 1, st[4])
        px(img, tx + 3, 1, st[0])

        px(img, tx, 2, st[0])
        px(img, tx + 1, 2, st[6])
        px(img, tx + 2, 2, st[5])
        px(img, tx + 3, 2, st[0])

        # Tooth front vertical face (2px tall: y=3..4) rising out of block top deck
        px(img, tx, 3, st[0])
        px(img, tx + 1, 3, st[3])
        px(img, tx + 2, 3, st[2])
        px(img, tx + 3, 3, st[0])

        px(img, tx, 4, st[1])
        px(img, tx + 1, 4, st[2])
        px(img, tx + 2, 4, st[1])
        px(img, tx + 3, 4, st[0])

        # Subtle drop shadow cast onto block deck to the right/front of each tooth
        px(img, tx + 4, 4, st[2])
        px(img, tx + 1, 5, st[3])
        px(img, tx + 2, 5, st[3])
        px(img, tx + 3, 5, st[2])

    # 5. Broad arrow-shaped nose at the front (x=20..29, y=1..12)
    # Shoulder collar at x=20 where broad arrow barbs flare 2px wider than the shaft
    vline(img, 20, 1, 3, st[0])   # back barb left outline
    px(img, 20, 4, st[3])         # machined neck crease
    px(img, 20, 5, st[5])
    px(img, 20, 6, st[4])
    vline(img, 20, 7, 9, st[1])   # inner corner crease behind jutting front barb
    vline(img, 20, 10, 12, st[0]) # front barb left outline

    # Tapering arrow top plane + 3px vertical front bevel face
    arrow_spans = [
        (21, 2, 8),
        (22, 2, 8),
        (23, 3, 7),
        (24, 3, 7),
        (25, 4, 6),
        (26, 4, 6),
        (27, 5, 5),
        (28, 5, 5),
    ]
    for x, y_top, y_bot in arrow_spans:
        # Back outline
        px(img, x, y_top - 1, st[0])
        # Horizontal top plane of broad arrow wedge
        for y in range(y_top, y_bot + 1):
            if y == 5:
                col = st[6] if x <= 27 else st[5]  # bright central arrow ridge
            elif y < 5:
                col = st[6] if (x <= 22 and y == y_top) else st[5]  # top-left lit upper facet
            else:
                col = st[5] if y == y_bot else st[4]  # lower facet + crisp front lip
            px(img, x, y, col)
        # 3/4 vertical front bevel face below the arrow's front edge
        face_top = st[3] if x <= 23 else st[2]
        face_mid = st[2]
        face_low = st[1]
        px(img, x, y_bot + 1, face_top)
        px(img, x, y_bot + 2, face_mid)
        px(img, x, y_bot + 3, face_low)
        # Bottom dark outline of arrow bevel
        px(img, x, y_bot + 4, st[0])

    # Crisp vertical tip edge of the arrow nose at x=29
    vline(img, 29, 5, 8, st[0])

    return img


def draw_upright_coin_slice(
    img: Image.Image,
    x0: int,
    y0: int,
    notched: bool = False,
) -> None:
    """Draw a thin flat round bronze coin standing edge-on like a slice (5px wide x 11px tall) in a narrow slot."""
    yl = PAL["yellow"]
    og = PAL["orange"]
    ku = PAL["kuro"]

    # Row-by-row thin elliptical slice: 1px bright flat edge on left + foreshortened circular bronze face
    # dy=0: rounded top arc
    hline(img, x0 + 1, x0 + 3, y0 + 0, yl[0])

    # dy=1: upper curve
    row1 = [yl[0], yl[5], yl[4], yl[2], yl[0]]
    for dx, c in enumerate(row1):
        px(img, x0 + dx, y0 + 1, c)

    if not notched:
        rows_mid = [
            [yl[0], yl[4], og[2], yl[3], yl[0]],  # dy=2
            [yl[0], yl[4], yl[3], yl[4], yl[0]],  # dy=3
            [yl[0], yl[4], yl[1], yl[3], yl[0]],  # dy=4 (stamped center mark)
            [yl[0], yl[3], yl[1], og[2], yl[0]],  # dy=5
        ]
        for idx, rcols in enumerate(rows_mid):
            for dx, c in enumerate(rcols):
                px(img, x0 + dx, y0 + 2 + idx, c)
    else:
        # Triangular V-bite missing cleanly from the upper-right exposed rim (dy=2..4, against transparent sky)
        # dy=2: steps inward 1px (dx=4 left transparent)
        for dx, c in enumerate([yl[0], yl[4], yl[3], yl[0]]):
            px(img, x0 + dx, y0 + 2, c)
        # dy=3: V-apex steps inward 2px (dx=3, 4 left transparent)
        for dx, c in enumerate([yl[0], yl[4], yl[0]]):
            px(img, x0 + dx, y0 + 3, c)
        # dy=4: lower jaw of bite slopes back out (dx=4 left transparent, bright top-lit notch bevel)
        for dx, c in enumerate([yl[0], yl[3], yl[4], yl[0]]):
            px(img, x0 + dx, y0 + 4, c)
        # dy=5: full 5px rim resumes below the triangular bite
        for dx, c in enumerate([yl[0], yl[3], yl[2], og[2], yl[0]]):
            px(img, x0 + dx, y0 + 5, c)

    # dy=6..8: lower half of thin round slice entering the stone ledge
    lower_rows = [
        [yl[0], yl[3], yl[4], yl[2], yl[0]],  # dy=6
        [yl[0], yl[3], yl[2], yl[1], yl[0]],  # dy=7
        [yl[0], yl[2], og[2], yl[1], yl[0]],  # dy=8
    ]
    for idx, rcols in enumerate(lower_rows):
        for dx, c in enumerate(rcols):
            px(img, x0 + dx, y0 + 6 + idx, c)

    # dy=9..10: curved bottom seated inside the dark narrow slot cut into the black stone top plane
    px(img, x0 + 0, y0 + 9, ku[0])
    px(img, x0 + 1, y0 + 9, yl[0])
    px(img, x0 + 2, y0 + 9, yl[2])
    px(img, x0 + 3, y0 + 9, yl[0])
    px(img, x0 + 4, y0 + 9, ku[0])

    px(img, x0 + 1, y0 + 10, ku[0])
    px(img, x0 + 2, y0 + 10, yl[0])
    px(img, x0 + 3, y0 + 10, ku[0])
    px(img, x0 + 4, y0 + 10, ku[5])  # lit right edge of narrow slot

    # Front chiseled stone lip of the narrow slot + small cast shadow to the right
    hline(img, x0 + 1, x0 + 3, y0 + 11, ku[5])
    px(img, x0 + 5, y0 + 8, ku[1])
    px(img, x0 + 5, y0 + 9, ku[1])


def draw_vault_token_trough() -> Image.Image:
    """32x32: 3 thin flat round bronze coins edge-on in narrow slots on a low black stone ledge + 1 flat coin with key mark."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ku = PAL["kuro"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    ink = PAL["ink"]

    # 1. Contact shadow beneath the low black stone ledge (y=21)
    px(img, 4, 21, ink[1])
    hline(img, 5, 27, 21, ink[0])
    px(img, 28, 21, ink[1])

    # 2. Low black stone holder / ledge (x=2..29, y=8..20) in strict 3/4 top-down view
    hline(img, 3, 28, 8, ku[0])    # back top outline
    vline(img, 2, 9, 19, ku[0])    # left vertical outline
    vline(img, 29, 9, 19, ku[0])   # right vertical outline
    hline(img, 3, 28, 20, ku[0])   # bottom base outline

    # Visible horizontal top plane of the black stone ledge (y=9..13: 5px deep, ~38% of stone height)
    rect(img, 3, 9, 28, 13, ku[3])
    hline(img, 3, 18, 9, ku[4])    # subtle top-left lit stone edge
    vline(img, 3, 9, 13, ku[4])
    vline(img, 28, 10, 13, ku[2])  # slight right-side falloff

    # 4th empty narrow slot on the right of the row (x=25..26, y=9..12) showing unobstructed slot cut
    rect(img, 25, 9, 26, 12, ku[0])
    vline(img, 27, 9, 12, ku[5])   # lit right chiseled wall of empty slot
    hline(img, 25, 27, 13, ku[5])  # lit front chiseled lip of empty slot

    # Chiseled front bevel lip of the black stone ledge (y=14)
    hline(img, 3, 4, 14, ku[6])
    hline(img, 5, 19, 14, ku[5])
    px(img, 10, 14, ku[3])         # tiny carved stone nick
    hline(img, 20, 28, 14, ku[4])

    # Front vertical chiseled stone face (y=15..19: 5px tall + bottom outline)
    hline(img, 3, 11, 15, ku[3])
    hline(img, 12, 28, 15, ku[2])
    hline(img, 3, 28, 16, ku[2])
    hline(img, 3, 28, 17, ku[1])   # recessed horizontal stone molding groove
    hline(img, 3, 12, 18, ku[3])   # lower stone plinth lip
    hline(img, 13, 28, 18, ku[2])
    hline(img, 3, 28, 19, ku[1])   # deep lower stone shadow

    # Vertical stone block joints on front face
    for jx in (9, 23):
        vline(img, jx, 15, 16, ku[0])
        vline(img, jx + 1, 15, 16, ku[3])

    # 3. Three thin flat round bronze coins standing edge-on like slices in narrow slots
    draw_upright_coin_slice(img, 4, 1, notched=False)
    draw_upright_coin_slice(img, 11, 1, notched=False)
    # Foremost upright disk stepped 1px forward in its slot with triangular bite missing from exposed rim
    draw_upright_coin_slice(img, 18, 2, notched=True)

    # 4. One thin flat round bronze coin lying flat in front (x=10..24, y=19..29) showing a stamped key mark
    # Soft contact shadow beneath the flat coin (y=30)
    px(img, 13, 30, ink[1])
    hline(img, 14, 21, 30, ink[0])
    px(img, 22, 30, ink[1])

    # Elliptical flat coin top surface (15px wide x 9px foreshortened circle: y=19..27) + 1px wafer-thin edge (y=28..29)
    hline(img, 14, 20, 19, yl[0])  # back rim outline

    # y=20 (x=12..22)
    hline(img, 12, 13, 20, yl[0])
    hline(img, 14, 16, 20, yl[5])
    hline(img, 17, 19, 20, yl[4])
    px(img, 20, 20, yl[3])
    hline(img, 21, 22, 20, yl[0])

    # y=21 (x=11..23)
    px(img, 11, 21, yl[0])
    px(img, 12, 21, yl[5])
    hline(img, 13, 16, 21, yl[4])
    hline(img, 17, 20, 21, yl[3])
    hline(img, 21, 22, 21, yl[2])
    px(img, 23, 21, yl[0])

    # y=22..25 (full 15px width: x=10..24)
    for y in range(22, 26):
        px(img, 10, y, yl[0])
        px(img, 11, y, yl[4] if y <= 24 else yl[3])
        for x in range(12, 23):
            # Subtle top-left to bottom-right metallic gradient across flat bronze coin face
            val = (x - 12) + (y - 22)
            if val <= 3:
                c = yl[4]
            elif val <= 8:
                c = yl[3]
            elif val <= 11:
                c = yl[2]
            else:
                c = og[2]
            px(img, x, y, c)
        px(img, 23, y, yl[2] if y <= 23 else yl[1])
        px(img, 24, y, yl[0])

    # y=26 (x=11..23)
    px(img, 11, 26, yl[0])
    px(img, 12, 26, yl[3])
    hline(img, 13, 18, 26, yl[3])
    hline(img, 19, 21, 26, yl[2])
    px(img, 22, 26, yl[1])
    px(img, 23, 26, yl[0])

    # y=27: bright front circular rim lip of the flat coin (x=11..23)
    px(img, 11, 27, yl[0])
    hline(img, 12, 13, 27, yl[3])
    hline(img, 14, 18, 27, yl[4])
    hline(img, 19, 20, 27, yl[3])
    hline(img, 21, 22, 27, yl[1])
    px(img, 23, 27, yl[0])

    # y=28: 1px thin vertical rim edge along front arc + dark side outlines
    hline(img, 12, 13, 28, yl[0])
    hline(img, 14, 16, 28, yl[2])
    hline(img, 17, 19, 28, yl[1])
    px(img, 20, 28, og[1])
    hline(img, 21, 22, 28, yl[0])

    # y=29: bottom dark outline of flat coin
    hline(img, 14, 20, 29, yl[0])

    # 5. Crisp stamped key mark centered on the flat bronze coin (x=13..21, y=22..25)
    # 3x3 hollow key bow ring on the left (x=13..15, y=22..24) with bright gold center hole
    hline(img, 13, 15, 22, yl[0])
    px(img, 13, 23, yl[0])
    px(img, 14, 23, yl[5])  # bright center hole inside key bow
    px(img, 15, 23, yl[0])
    hline(img, 13, 15, 24, yl[0])

    # Horizontal key shaft extending right (x=16..21, y=23)
    hline(img, 16, 21, 23, yl[0])

    # Two distinct downward key bit teeth (x=19 and x=21)
    px(img, 19, 24, yl[0])  # inner ward tooth
    px(img, 20, 24, yl[4])  # lit gap between teeth
    px(img, 21, 24, yl[0])  # outer longer bit tooth
    px(img, 21, 25, yl[0])

    # 1px embossed specular bevel highlights catching top-left light below/right of the stamp
    hline(img, 13, 15, 25, yl[4])
    hline(img, 16, 18, 24, yl[5])
    px(img, 22, 23, yl[4])
    px(img, 22, 24, yl[4])
    px(img, 22, 25, yl[4])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dungeon-wedge-heel", (32, 16), draw_dungeon_wedge_heel()),
        ("fa-vault-token-trough", (32, 32), draw_vault_token_trough()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()