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
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def fill_rect(img, x0, y0, x1, y1, rgba):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, rgba)


def hline(img, x0, x1, y, rgba):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, rgba)


def vline(img, x, y0, y1, rgba):
    for y in range(y0, y1 + 1):
        put_px(img, x, y, rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_smiths_tilt_bin():
    """
    32x48 px tall wooden cabinet in 3/4 top-down view with three slightly open
    tilt-out wooden bins on the front, each showing a few scattered grey iron
    nails inside from above; no rows of white shapes.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the cabinet base (y=44..46)
    hline(img, 5, 26, 46, pave[0])
    hline(img, 7, 24, 46, ink[0])
    hline(img, 3, 28, 45, pave[0])
    hline(img, 5, 26, 45, ink[0])
    hline(img, 9, 22, 44, ink[0])

    # 2. Top plane of tall wooden cabinet (y=2..13, x=3..28) -> 12px tall (~27% of 44px object height)
    hline(img, 4, 27, 2, wood[0])
    vline(img, 3, 3, 13, wood[0])
    vline(img, 28, 3, 13, wood[0])

    # Raised tray rim around top plane (lit from top-left)
    hline(img, 4, 16, 3, wood[6])
    hline(img, 17, 26, 3, wood[5])
    put_px(img, 27, 3, wood[3])
    vline(img, 4, 4, 8, wood[6])
    vline(img, 4, 9, 12, wood[5])
    vline(img, 27, 4, 9, wood[3])
    vline(img, 27, 10, 12, wood[2])

    # Recessed wooden tray surface on top plane (x=5..26, y=4..11)
    hline(img, 5, 26, 4, wood[2])  # inner back rim shadow
    for y in range(5, 12):
        for x in range(5, 27):
            if x + y < 18:
                c = wood[5]
            elif x < 21:
                c = wood[4]
            else:
                c = wood[3]
            put_px(img, x, y, c)

    # Plank joint & subtle wood grain on top plane
    hline(img, 5, 26, 8, wood[2])
    hline(img, 6, 17, 9, wood[5])
    vline(img, 12, 5, 7, wood[3])
    vline(img, 21, 9, 11, wood[2])
    hline(img, 8, 10, 6, wood[6])

    # Two loose iron nails asymmetrically resting on right side of top tray
    put_px(img, 18, 6, steel[1])
    put_px(img, 19, 6, steel[3])
    put_px(img, 20, 6, steel[4])
    put_px(img, 21, 6, steel[2])
    put_px(img, 19, 7, wood[2])

    put_px(img, 21, 10, steel[2])
    put_px(img, 22, 10, steel[3])
    put_px(img, 23, 9, steel[1])

    # Front lip and cornice thickness of top plane (y=12..13)
    hline(img, 4, 15, 12, wood[6])
    hline(img, 16, 24, 12, wood[5])
    hline(img, 25, 27, 12, wood[4])

    hline(img, 4, 14, 13, wood[4])
    hline(img, 15, 23, 13, wood[3])
    hline(img, 24, 27, 13, wood[2])

    # 3. Cabinet front frame, stiles, rails, and feet (y=14..45, x=4..27)
    vline(img, 4, 14, 44, wood[0])
    vline(img, 27, 14, 44, wood[0])

    # Cornice cast shadow
    hline(img, 5, 26, 14, wood[1])

    # Left vertical wooden stile (x=5..6)
    vline(img, 5, 15, 29, wood[5])
    vline(img, 5, 30, 43, wood[4])
    vline(img, 6, 15, 27, wood[4])
    vline(img, 6, 28, 43, wood[3])

    # Right vertical wooden stile (x=25..26)
    vline(img, 25, 15, 26, wood[3])
    vline(img, 25, 27, 43, wood[2])
    vline(img, 26, 15, 25, wood[2])
    vline(img, 26, 26, 43, wood[1])

    # Horizontal divider rails between the 3 tilt-out bins
    for ry in (15, 24, 33):
        hline(img, 6, 15, ry, wood[4])
        hline(img, 16, 23, ry, wood[3])
        hline(img, 24, 25, ry, wood[2])

    # Bottom base rail (y=42..43) and corner feet (y=44..45)
    hline(img, 5, 14, 42, wood[4])
    hline(img, 15, 23, 42, wood[3])
    hline(img, 24, 26, 42, wood[2])

    hline(img, 5, 8, 43, wood[2])
    hline(img, 9, 22, 43, wood[0])  # kickspace bottom outline
    hline(img, 23, 26, 43, wood[1])

    # Left foot
    put_px(img, 4, 44, wood[0])
    put_px(img, 5, 44, wood[3])
    put_px(img, 6, 44, wood[2])
    put_px(img, 7, 44, wood[2])
    put_px(img, 8, 44, wood[0])
    hline(img, 4, 8, 45, wood[0])

    # Right foot
    put_px(img, 23, 44, wood[0])
    put_px(img, 24, 44, wood[2])
    put_px(img, 25, 44, wood[1])
    put_px(img, 26, 44, wood[1])
    put_px(img, 27, 44, wood[0])
    hline(img, 23, 27, 45, wood[0])

    # 4. Three tilt-out bins (y_top = 16, 25, 34), each tilted slightly open
    bin_nails = [
        # Sparse diagonal/horizontal dark-grey steel nails (no white, no rows)
        [((10, 1), steel[4]), ((11, 1), steel[3]), ((12, 2), steel[2]),
         ((18, 2), steel[3]), ((19, 2), steel[4]), ((20, 2), steel[2])],
        [((9, 2), steel[2]), ((10, 2), steel[3]), ((11, 1), steel[4]),
         ((15, 2), steel[4]), ((16, 2), steel[3]), ((17, 2), steel[2]),
         ((21, 1), steel[3]), ((22, 2), steel[2])],
        [((9, 1), steel[3]), ((10, 2), steel[4]), ((11, 2), steel[2]),
         ((14, 2), steel[2]), ((15, 1), steel[3]),
         ((19, 2), steel[4]), ((20, 2), steel[3]), ((21, 1), steel[2])],
    ]

    for idx, y0 in enumerate((16, 25, 34)):
        # dy=0: deep shadow under cabinet rail
        hline(img, 7, 24, y0, dwood[0])

        # dy=1: open interior cavity seen from above + inner gusset cheeks
        put_px(img, 7, y0 + 1, cedar[3])
        hline(img, 8, 18, y0 + 1, dwood[1])
        hline(img, 19, 23, y0 + 1, dwood[0])
        put_px(img, 24, y0 + 1, cedar[1])

        # dy=2: wider forward part of open mouth + angled side gussets
        put_px(img, 6, y0 + 2, cedar[0])
        put_px(img, 7, y0 + 2, cedar[4])
        hline(img, 8, 15, y0 + 2, dwood[2])
        hline(img, 16, 23, y0 + 2, dwood[1])
        put_px(img, 24, y0 + 2, cedar[2])
        put_px(img, 25, y0 + 2, cedar[0])

        # Scattered steel nails inside the open top gap
        for (nx, ndy), ncol in bin_nails[idx]:
            put_px(img, nx, y0 + ndy, ncol)

        # dy=3: protruding top lip of tilted bin front (x=6..25, catching top-left light)
        put_px(img, 6, y0 + 3, cedar[0])
        hline(img, 7, 16, y0 + 3, cedar[5])
        hline(img, 17, 23, y0 + 3, cedar[4])
        put_px(img, 24, y0 + 3, cedar[3])
        put_px(img, 25, y0 + 3, cedar[0])

        # dy=4: upper tilted front panel (still overhanging at x=6..25)
        put_px(img, 6, y0 + 4, cedar[0])
        hline(img, 7, 13, y0 + 4, cedar[4])
        hline(img, 14, 21, y0 + 4, cedar[3])
        hline(img, 22, 24, y0 + 4, cedar[2])
        put_px(img, 25, y0 + 4, cedar[0])

        # dy=5: mid tilted front panel (tapering back to x=7..24) + small iron pull tab
        hline(img, 7, 13, y0 + 5, cedar[3])
        hline(img, 18, 23, y0 + 5, cedar[2])
        put_px(img, 24, y0 + 5, cedar[1])
        put_px(img, 14, y0 + 5, steel[1])
        put_px(img, 15, y0 + 5, steel[3])
        put_px(img, 16, y0 + 5, steel[2])
        put_px(img, 17, y0 + 5, steel[0])

        # dy=6: lower receding slope of tilted bin front
        hline(img, 7, 13, y0 + 6, cedar[2])
        put_px(img, 14, y0 + 6, cedar[1])
        hline(img, 15, 16, y0 + 6, cedar[0])
        hline(img, 17, 24, y0 + 6, cedar[1])

        # dy=7: bottom pivot hinge crease
        hline(img, 7, 18, y0 + 7, cedar[0])
        hline(img, 19, 24, y0 + 7, wood[0])

    return img


def draw_butterfly_hinge(img, cx, kuro):
    """Draw one big black-iron butterfly hinge flat across the y=8 lid seam."""
    # Upper flared butterfly wing (y=5..7)
    row5 = [kuro[0], kuro[3], kuro[3], kuro[2], kuro[2], kuro[1], kuro[0]]
    for dx, col in enumerate(row5, start=-3):
        put_px(img, cx + dx, 5, col)

    row6 = [kuro[0], kuro[2], kuro[2], kuro[1], kuro[0]]
    for dx, col in enumerate(row6, start=-2):
        put_px(img, cx + dx, 6, col)

    row7 = [kuro[0], kuro[2], kuro[0]]
    for dx, col in enumerate(row7, start=-1):
        put_px(img, cx + dx, 7, col)

    # Central horizontal hinge knuckle barrel along y=8 seam
    row8 = [kuro[1], kuro[4], kuro[3], kuro[2], kuro[0]]
    for dx, col in enumerate(row8, start=-2):
        put_px(img, cx + dx, 8, col)

    # Lower flared butterfly wing (y=9..12)
    row9 = [kuro[0], kuro[2], kuro[0]]
    for dx, col in enumerate(row9, start=-1):
        put_px(img, cx + dx, 9, col)

    row10 = [kuro[0], kuro[3], kuro[2], kuro[1], kuro[0]]
    for dx, col in enumerate(row10, start=-2):
        put_px(img, cx + dx, 10, col)

    row11 = [kuro[0], kuro[3], kuro[2], kuro[2], kuro[1], kuro[1], kuro[0]]
    for dx, col in enumerate(row11, start=-3):
        put_px(img, cx + dx, 11, col)

    hline(img, cx - 3, cx + 3, 12, kuro[0])


def draw_forge_hinge_chest():
    """
    32x32 px plain dark wooden tool chest in 3/4 top-down view with big black
    iron butterfly hinges flat on its closed lid, a single iron loop handle on
    the right side, and a central iron hasp lock; no paired shapes on the front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dwood = PAL["darkwood"]
    wood = PAL["wood"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under chest base (y=27..29)
    hline(img, 5, 23, 29, pave[0])
    hline(img, 7, 21, 29, ink[0])
    hline(img, 3, 25, 28, pave[0])
    hline(img, 4, 24, 28, ink[0])
    hline(img, 2, 26, 27, pave[0])
    put_px(img, 25, 27, ink[0])

    # 2. Lid top plane (y=4..13, x=2..25) -> 10px tall (~41.7% of 24px chest height)
    hline(img, 3, 24, 4, dwood[0])
    vline(img, 2, 5, 14, dwood[0])
    vline(img, 25, 5, 14, dwood[0])

    for y in range(5, 14):
        for x in range(3, 25):
            if x + y < 16:
                c = dwood[5]
            elif x < 22:
                c = dwood[4]
            else:
                c = dwood[3]
            put_px(img, x, y, c)

    # Top-left sunlit bevel & subtle wood grain on lid
    hline(img, 3, 12, 5, wood[4])
    vline(img, 3, 5, 10, wood[4])
    hline(img, 12, 15, 6, dwood[5])
    hline(img, 4, 8, 10, dwood[5])

    # Horizontal split-lid plank seam across y=8
    hline(img, 3, 24, 8, dwood[2])
    hline(img, 3, 18, 9, dwood[5])

    # Crisp front top-edge highlight of lid at y=13
    hline(img, 3, 13, 13, wood[4])
    hline(img, 14, 21, 13, dwood[5])
    hline(img, 22, 24, 13, dwood[4])

    # Big black iron butterfly hinges lying flat across the lid seam
    draw_butterfly_hinge(img, 8, kuro)
    draw_butterfly_hinge(img, 19, kuro)

    # 3. Overhanging lid front rim (y=14..15, x=2..25)
    hline(img, 3, 11, 14, dwood[4])
    hline(img, 12, 20, 14, dwood[3])
    hline(img, 21, 24, 14, dwood[2])
    hline(img, 2, 25, 15, dwood[0])

    # 4. Plain dark wooden chest front face & continuous plinth (y=16..27, x=3..24)
    vline(img, 3, 16, 27, dwood[0])
    vline(img, 24, 16, 27, dwood[0])
    hline(img, 3, 24, 27, dwood[0])

    # Cast shadow directly under lid overhang
    hline(img, 4, 23, 16, dwood[1])

    # Plain horizontal dark wood front planks (no paired shapes anywhere on front)
    for y in range(17, 25):
        for x in range(4, 24):
            if x == 4 and y < 22:
                c = dwood[4]
            elif x < 14:
                c = dwood[3]
            elif x < 23:
                c = dwood[2]
            else:
                c = dwood[1]
            put_px(img, x, y, c)

    # Single horizontal plank joint across front wall
    hline(img, 4, 23, 21, dwood[1])
    hline(img, 4, 11, 22, dwood[4])

    # Continuous molded wooden plinth base (y=25..26)
    hline(img, 4, 11, 25, dwood[4])
    hline(img, 12, 19, 25, dwood[3])
    hline(img, 20, 23, 25, dwood[2])
    hline(img, 4, 12, 26, dwood[2])
    hline(img, 13, 23, 26, dwood[1])

    # 5. Single central black-iron hasp lock on front (x=12..15, y=14..22)
    vline(img, 12, 14, 21, kuro[0])
    vline(img, 15, 14, 21, kuro[0])
    put_px(img, 13, 14, kuro[4])
    put_px(img, 14, 14, kuro[3])
    hline(img, 13, 14, 15, kuro[1])  # hinge fold over lid lip
    put_px(img, 13, 16, kuro[3])
    put_px(img, 14, 16, kuro[2])
    put_px(img, 13, 17, kuro[3])
    put_px(img, 14, 17, kuro[2])
    # Protruding staple & turn-latch
    put_px(img, 13, 18, kuro[5])
    put_px(img, 14, 18, kuro[3])
    put_px(img, 13, 19, kuro[4])
    put_px(img, 14, 19, kuro[1])
    # Lower strap tip
    put_px(img, 13, 20, kuro[3])
    put_px(img, 14, 20, kuro[2])
    put_px(img, 13, 21, kuro[2])
    put_px(img, 14, 21, kuro[1])
    hline(img, 13, 14, 22, kuro[0])

    # 6. Single black-iron loop handle mounted on the right side (x=25..29, y=17..24)
    put_px(img, 25, 17, kuro[0])
    vline(img, 25, 18, 19, kuro[2])
    vline(img, 25, 20, 21, kuro[0])
    vline(img, 25, 22, 23, kuro[1])
    put_px(img, 25, 24, kuro[0])

    # Top bar of side loop
    hline(img, 26, 28, 17, kuro[0])
    put_px(img, 26, 18, kuro[4])
    put_px(img, 27, 18, kuro[3])
    put_px(img, 28, 18, kuro[2])
    put_px(img, 29, 18, kuro[0])

    # Inner outline + outer vertical grip bar (leaving (26, 20..21) transparent hole)
    hline(img, 26, 27, 19, kuro[0])
    put_px(img, 28, 19, kuro[3])
    put_px(img, 29, 19, kuro[0])

    vline(img, 27, 20, 21, kuro[0])
    put_px(img, 28, 20, kuro[3])
    put_px(img, 28, 21, kuro[2])
    vline(img, 29, 20, 22, kuro[0])

    # Bottom bar of side loop
    hline(img, 26, 27, 22, kuro[0])
    put_px(img, 28, 22, kuro[2])

    put_px(img, 26, 23, kuro[2])
    put_px(img, 27, 23, kuro[2])
    put_px(img, 28, 23, kuro[1])
    put_px(img, 29, 23, kuro[0])

    hline(img, 26, 28, 24, kuro[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-smiths-tilt-bin", (32, 48), draw_smiths_tilt_bin()),
        ("fa-forge-hinge-chest", (32, 32), draw_forge_hinge_chest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()