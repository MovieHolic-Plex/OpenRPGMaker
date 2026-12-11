import math
import os
import pathlib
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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(col), 255) for col in cols]
    for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(col) for cols in PALETTE.values() for col in cols
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vspan(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_chalk_nugget() -> Image.Image:
    """16x16: Single fist-shaped chalk lump on a broad broken face, clean white top plane above chipped blue-grey edge."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    W = RAMPS["white"]
    CW = RAMPS["coolwhite"]
    T = RAMPS["tile"]
    SH0 = c("asphalt", 0)
    SH1 = c("asphalt", 1)

    # Soft opaque contact shadow under the broad flat broken resting face
    hspan(img, 2, 14, 14, SH1)
    hspan(img, 3, 12, 14, SH0)
    px(img, 1, 13, SH1)
    px(img, 13, 13, SH0)
    px(img, 14, 11, SH1)

    # Row 1: fist-knuckle crown outline
    hspan(img, 5, 8, 1, W[0])
    px(img, 9, 1, CW[0])

    # Row 2: upper clean white top plane
    hspan(img, 3, 4, 2, W[0])
    hspan(img, 5, 8, 2, W[6])
    px(img, 9, 2, W[5])
    hspan(img, 10, 11, 2, CW[0])

    # Row 3: broad clean white top plane
    px(img, 2, 3, W[0])
    hspan(img, 3, 8, 3, W[6])
    hspan(img, 9, 11, 3, W[5])
    px(img, 12, 3, CW[0])

    # Row 4: clean white top plane extending forward
    px(img, 2, 4, W[0])
    hspan(img, 3, 6, 4, W[6])
    hspan(img, 7, 10, 4, W[5])
    hspan(img, 11, 12, 4, W[4])
    px(img, 13, 4, T[2])

    # Row 5: front brink of clean white top plane with first blue-grey chip notch
    px(img, 2, 5, T[2])
    hspan(img, 3, 4, 5, W[6])
    hspan(img, 5, 8, 5, W[5])
    px(img, 9, 5, T[6])
    hspan(img, 10, 11, 5, W[4])
    px(img, 12, 5, T[5])
    px(img, 13, 5, T[1])

    # Row 6: chipped blue-grey edge across the fist lump
    px(img, 1, 6, T[2])
    hspan(img, 2, 3, 6, T[6])
    px(img, 4, 6, W[5])
    px(img, 5, 6, T[6])
    px(img, 6, 6, T[5])
    px(img, 7, 6, T[4])
    px(img, 8, 6, T[5])
    px(img, 9, 6, T[3])
    px(img, 10, 6, T[5])
    px(img, 11, 6, T[4])
    px(img, 12, 6, T[3])
    px(img, 13, 6, T[1])

    # Row 7: lower scalloped facets of the chipped blue-grey edge
    px(img, 1, 7, T[2])
    px(img, 2, 7, CW[5])
    px(img, 3, 7, T[5])
    px(img, 4, 7, T[6])
    px(img, 5, 7, T[4])
    px(img, 6, 7, CW[4])
    px(img, 7, 7, T[5])
    px(img, 8, 7, T[3])
    px(img, 9, 7, T[4])
    hspan(img, 10, 11, 7, T[3])
    px(img, 12, 7, T[2])
    px(img, 13, 7, T[0])

    # Row 8: angular broken mineral front faces (left lit facet, cleavage ridge, broad center face, right shadow facet)
    px(img, 1, 8, T[1])
    px(img, 2, 8, CW[5])
    hspan(img, 3, 4, 8, CW[4])
    px(img, 5, 8, CW[5])
    hspan(img, 6, 7, 8, CW[3])
    px(img, 8, 8, CW[2])
    px(img, 9, 8, T[5])
    px(img, 10, 8, T[3])
    px(img, 11, 8, T[4])
    px(img, 12, 8, T[3])
    px(img, 13, 8, T[0])

    # Row 9: broad broken front face widening toward base
    px(img, 1, 9, T[1])
    hspan(img, 2, 3, 9, CW[4])
    px(img, 4, 9, CW[3])
    px(img, 5, 9, CW[4])
    px(img, 6, 9, CW[3])
    hspan(img, 7, 8, 9, CW[2])
    px(img, 9, 9, CW[1])
    px(img, 10, 9, T[4])
    px(img, 11, 9, T[3])
    px(img, 12, 9, T[2])
    px(img, 13, 9, T[0])

    # Row 10: lower broad broken face
    px(img, 1, 10, T[1])
    hspan(img, 2, 3, 10, CW[3])
    px(img, 4, 10, CW[2])
    px(img, 5, 10, CW[3])
    px(img, 6, 10, CW[2])
    px(img, 7, 10, CW[1])
    px(img, 8, 10, T[4])
    px(img, 9, 10, CW[1])
    hspan(img, 10, 11, 10, T[3])
    px(img, 12, 10, T[2])
    px(img, 13, 10, T[0])

    # Row 11: broad broken foot bevel
    px(img, 1, 11, T[0])
    px(img, 2, 11, CW[2])
    hspan(img, 3, 5, 11, CW[1])
    hspan(img, 6, 7, 11, T[4])
    hspan(img, 8, 9, 11, T[3])
    hspan(img, 10, 11, 11, T[2])
    px(img, 12, 11, T[1])
    px(img, 13, 11, T[0])

    # Row 12: basal rim of broad broken resting face + small broken chalk crumb on right
    px(img, 1, 12, SH1)
    px(img, 2, 12, T[0])
    hspan(img, 3, 5, 12, T[3])
    hspan(img, 6, 9, 12, T[2])
    hspan(img, 10, 11, 12, T[1])
    px(img, 12, 12, T[0])
    px(img, 13, 12, SH0)
    px(img, 14, 12, CW[3])

    # Row 13: flat resting outline on broad broken face
    hspan(img, 2, 12, 13, T[0])
    px(img, 14, 13, T[1])

    return img


def draw_flask_shoulder_apron() -> Image.Image:
    """32x48: Broad ochre apron over a freestanding oak crossbar, triangular flask filling deep blue front pocket, two wooden feet below hem."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    WD = RAMPS["wood"]
    YL = RAMPS["yellow"]
    BL = RAMPS["blue"]
    GL = RAMPS["glass"]
    TL = RAMPS["teal"]
    CD = RAMPS["cedar"]
    SH0 = c("asphalt", 0)
    SH1 = c("asphalt", 1)

    # 1. Ground contact shadow under the freestanding stand and two wooden feet
    hspan(img, 4, 27, 45, SH1)
    hspan(img, 12, 19, 44, SH1)
    hspan(img, 5, 12, 46, SH0)
    hspan(img, 19, 26, 46, SH0)
    px(img, 4, 46, SH1)
    px(img, 13, 46, SH1)
    px(img, 18, 46, SH1)
    px(img, 27, 46, SH1)

    # 2. Two wooden feet below the hem (3/4 trestle feet jutting forward) + recessed stretcher bar
    rect(img, 12, 38, 19, 40, WD[0])
    hspan(img, 13, 18, 39, WD[1])

    # Left wooden foot (x=5..12, y=38..45)
    rect(img, 6, 38, 12, 40, WD[0])
    rect(img, 5, 40, 12, 45, WD[0])
    hspan(img, 7, 11, 39, WD[2])  # cast shadow directly under apron hem
    # 3/4 top plane of left foot (y=40..42)
    rect(img, 6, 40, 8, 42, WD[6])
    rect(img, 9, 40, 10, 42, WD[5])
    vspan(img, 11, 40, 42, WD[4])
    px(img, 5, 40, (0, 0, 0, 0))
    px(img, 6, 40, WD[0])
    # Front toe face of left foot (y=43..44)
    rect(img, 6, 43, 8, 44, WD[4])
    rect(img, 9, 43, 10, 44, WD[3])
    vspan(img, 11, 43, 44, WD[2])

    # Right wooden foot (x=19..26, y=38..45)
    rect(img, 19, 38, 25, 40, WD[0])
    rect(img, 19, 40, 26, 45, WD[0])
    hspan(img, 20, 24, 39, WD[1])  # cast shadow under apron hem
    # 3/4 top plane of right foot (y=40..42)
    rect(img, 20, 40, 22, 42, WD[5])
    rect(img, 23, 40, 24, 42, WD[4])
    vspan(img, 25, 40, 42, WD[3])
    px(img, 26, 40, (0, 0, 0, 0))
    px(img, 25, 40, WD[0])
    # Front toe face of right foot (y=43..44)
    rect(img, 20, 43, 22, 44, WD[3])
    rect(img, 23, 43, 25, 44, WD[2])

    # 3. Freestanding oak crossbar & top center post cap (3/4 view)
    # Crossbar beam (x=2..29, y=6..14): 4px top plane (y=7..10) + 3px front face (y=11..13)
    rect(img, 2, 6, 29, 14, WD[0])
    rect(img, 3, 7, 15, 10, WD[6])
    rect(img, 16, 7, 25, 10, WD[5])
    rect(img, 26, 7, 28, 10, WD[4])
    # Woodgrain accents on oak crossbar top plane
    hspan(img, 3, 5, 9, WD[5])
    hspan(img, 13, 17, 8, WD[4])
    hspan(img, 26, 28, 9, WD[3])
    # Front face of oak crossbar
    rect(img, 3, 11, 14, 13, WD[4])
    hspan(img, 3, 5, 13, WD[3])
    rect(img, 15, 11, 25, 13, WD[3])
    rect(img, 26, 11, 28, 13, WD[2])
    vspan(img, 28, 11, 13, WD[1])

    # Central oak stand post finial rising through neck opening (x=13..18, y=2..7)
    rect(img, 13, 2, 18, 6, WD[0])
    hspan(img, 14, 17, 3, WD[6])
    hspan(img, 14, 17, 4, WD[5])
    px(img, 14, 4, WD[6])
    hspan(img, 14, 15, 5, WD[4])
    hspan(img, 16, 17, 5, WD[3])
    hspan(img, 13, 18, 6, WD[3])
    px(img, 13, 6, WD[2])
    px(img, 18, 6, WD[2])

    # 4. Broad ochre apron draped over the oak crossbar (x=4..27, y=5..38)
    # Side waist-tie knots peeking on left and right (y=22..24)
    rect(img, 3, 22, 4, 24, YL[0])
    px(img, 3, 23, YL[3])
    rect(img, 27, 22, 28, 24, YL[0])
    px(img, 28, 23, YL[1])

    # Shoulder yokes wrapping over the top plane of the oak crossbar (x=6..12 and x=19..25, y=5..11)
    rect(img, 6, 5, 12, 12, YL[0])
    rect(img, 19, 5, 25, 12, YL[0])
    # Cast shadows from shoulder straps onto exposed oak crossbar ends
    vspan(img, 5, 7, 13, WD[2])
    vspan(img, 26, 7, 10, WD[3])
    vspan(img, 26, 11, 13, WD[1])

    # Broad main apron body (flaring smoothly to x=4..27)
    rect(img, 5, 9, 26, 13, YL[0])
    # Re-carve the central neck scoop so the oak post & center crossbar top show cleanly
    rect(img, 12, 6, 19, 8, WD[5])
    hspan(img, 13, 18, 7, WD[5])
    hspan(img, 14, 17, 6, WD[3])
    px(img, 13, 6, WD[0])
    px(img, 18, 6, WD[0])
    vspan(img, 12, 6, 8, YL[0])
    vspan(img, 19, 6, 8, YL[0])
    hspan(img, 13, 18, 8, WD[2])  # shadow of collar on oak crossbar
    hspan(img, 13, 18, 9, YL[0])  # collar scoop top outline

    # Apron torso and broad skirt (x=4..27, y=13..37, curved forward hem y=38 across x=7..24)
    rect(img, 4, 13, 27, 37, YL[0])
    hspan(img, 7, 24, 38, YL[0])

    # Fill ochre fabric planes:
    # 3/4 top-facing shoulder yoke planes (y=6..11)
    rect(img, 7, 6, 11, 11, YL[4])
    rect(img, 7, 6, 10, 9, YL[5])  # bright top-left shoulder plane highlight
    hspan(img, 7, 11, 10, YL[3])  # front shoulder ridge seam
    rect(img, 20, 6, 24, 11, YL[3])
    rect(img, 20, 6, 22, 9, YL[4])
    hspan(img, 20, 24, 10, YL[2])

    # Broad apron front & cylindrical side-wrap shading (y=10..36)
    for y in range(10, 38):
        if y < 13:
            xl, xr = 6, 25
        else:
            xl, xr = 5, 26
        if y == 37:
            xl, xr = 7, 24
        for x in range(xl, xr + 1):
            if y == 10 and 12 <= x <= 19:
                col = YL[5] if x <= 16 else YL[4]  # thick rolled collar highlight
            elif x <= 6:
                col = YL[4]
            elif x <= 8:
                col = YL[5] if 13 <= y <= 27 else YL[4]
            elif x <= 18:
                col = YL[3]
            elif x <= 22:
                col = YL[2]
            else:
                col = YL[1]
            px(img, x, y, col)

    # Restore shoulder top planes above y=11
    rect(img, 7, 6, 10, 9, YL[5])
    vspan(img, 11, 6, 9, YL[4])
    rect(img, 20, 6, 22, 9, YL[4])
    rect(img, 23, 6, 24, 9, YL[3])

    # Fabric fold details & stitched 3/4 curved bottom hem
    vspan(img, 6, 28, 35, YL[3])
    vspan(img, 23, 15, 35, YL[2])
    vspan(img, 24, 14, 35, YL[1])
    # Curved hem stitching line
    hspan(img, 5, 6, 35, YL[2])
    hspan(img, 7, 18, 36, YL[2])
    hspan(img, 19, 24, 36, YL[1])
    hspan(img, 25, 26, 35, YL[1])
    hspan(img, 8, 17, 35, YL[4])  # subtle raised ridge above stitched hem

    # 5. Deep blue front pocket back opening (x=8..23, y=22..26) behind the flask
    rect(img, 8, 22, 23, 26, BL[0])
    rect(img, 9, 23, 22, 25, BL[1])

    # 6. Large triangular flask (Erlenmeyer cone) filling the pocket (y=11..27 visible)
    # Cast shadow from flask neck/shoulders onto ochre chest
    vspan(img, 19, 14, 16, YL[2])
    px(img, 20, 17, YL[2])
    px(img, 21, 18, YL[1])
    px(img, 22, 19, YL[1])
    px(img, 23, 20, YL[1])

    # Cork stopper (x=13..18, y=11..13) in 3/4 view
    hspan(img, 14, 17, 11, CD[0])
    px(img, 13, 12, CD[0])
    hspan(img, 14, 15, 12, CD[6])
    hspan(img, 16, 17, 12, CD[4])
    px(img, 18, 12, CD[0])
    px(img, 13, 13, CD[0])
    px(img, 14, 13, CD[5])
    hspan(img, 15, 16, 13, CD[3])
    px(img, 17, 13, CD[2])
    px(img, 18, 13, CD[0])

    # Flared glass mouth lip (x=12..19, y=14..15)
    px(img, 12, 14, GL[0])
    hspan(img, 13, 15, 14, GL[6])
    hspan(img, 16, 17, 14, GL[5])
    px(img, 18, 14, GL[3])
    px(img, 19, 14, GL[0])

    px(img, 12, 15, GL[0])
    px(img, 13, 15, GL[5])
    hspan(img, 14, 16, 15, GL[4])
    hspan(img, 17, 18, 15, GL[2])
    px(img, 19, 15, GL[0])

    # Narrow cylindrical neck (x=13..18, y=16)
    px(img, 13, 16, GL[0])
    px(img, 14, 16, GL[6])
    px(img, 15, 16, GL[4])
    px(img, 16, 16, GL[3])
    px(img, 17, 16, GL[2])
    px(img, 18, 16, GL[0])

    # 45-degree sloping triangular flask cone (y=17..26), widening from 6px to 14px (filling x=9..22!)
    for y in range(17, 27):
        grow = min(4, y - 17)
        xl = 13 - grow
        xr = 18 + grow
        px(img, xl, y, GL[0])
        px(img, xr, y, GL[0])
        for x in range(xl + 1, xr):
            if x == xl + 1:
                col = GL[6]  # crisp diagonal glass highlight along left triangular slope
            elif y < 20:
                if x == xl + 2:
                    col = GL[5]
                elif x <= 16:
                    col = GL[3]
                elif x == xr - 1:
                    col = GL[1]
                else:
                    col = GL[2]
            elif y == 20:
                # 3/4 liquid meniscus ring inside the triangular cone
                if x <= 14:
                    col = TL[5]
                elif x <= 18:
                    col = TL[4]
                else:
                    col = TL[3]
            else:
                # Bright potion filling the wide triangular flask body
                if x == xl + 2:
                    col = TL[5] if y <= 22 else TL[4]
                elif x <= 16:
                    col = TL[4]
                elif x <= 19:
                    col = TL[3]
                elif x == xr - 1:
                    col = GL[2]
                else:
                    col = TL[2]
            px(img, x, y, col)

    # 7. Deep blue front pocket front panel (x=8..23, y=23..34), stretched full by the wide triangular flask base
    pocket_top = {
        8: 23, 9: 23,
        10: 24, 11: 25,
        12: 26, 13: 26, 14: 26, 15: 26, 16: 26, 17: 26, 18: 26, 19: 26,
        20: 25, 21: 24,
        22: 23, 23: 23,
    }
    for x in range(8, 24):
        yt = pocket_top[x]
        yb = 33 if x in (8, 23) else 34
        for y in range(yt, yb + 1):
            if x in (8, 23) or y == yt or y == yb:
                col = BL[0]
            elif y == yt + 1:
                # Thick rolled front pocket lip curving in 3/4 perspective
                col = BL[5] if x <= 14 else (BL[4] if x <= 19 else BL[3])
            else:
                # 3D triangular bulge inside the deep blue pocket matching the flask corners
                if x in (9, 10) and y >= 26:
                    col = BL[4]
                elif x == 11 and y <= 31:
                    col = BL[4]
                elif x <= 15 and y <= 32:
                    col = BL[3]
                elif x <= 19 and y <= 32:
                    col = BL[2]
                else:
                    col = BL[1]
            px(img, x, y, col)

    # Subtle stitched seam dots & pocket cast shadow on the ochre apron
    px(img, 10, 32, BL[4])
    px(img, 13, 33, BL[2])
    px(img, 18, 33, BL[1])
    vspan(img, 24, 24, 34, YL[1])
    hspan(img, 10, 23, 35, YL[1])

    return img


def draw_wax_dipped_potion_case() -> Image.Image:
    """32x32: Squat medicine coffer with ridged crimson wax shell over one half of lid, three thick drips crossing pale wood and brass front clasp."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    CR = RAMPS["cream"]
    YL = RAMPS["yellow"]
    RD = RAMPS["red"]
    SH0 = c("asphalt", 0)
    SH1 = c("asphalt", 1)

    # 1. Soft stepped opaque contact shadow under the squat coffer
    hspan(img, 2, 30, 28, SH1)
    hspan(img, 3, 28, 28, SH0)
    hspan(img, 4, 27, 29, SH1)
    px(img, 2, 27, SH1)
    hspan(img, 29, 30, 27, SH1)

    # 2. Squat pale wood medicine coffer (3/4 top-down lid y=5..14, front face y=15..27)
    # Lid top plane (3/4 perspective foreshortening: x=4..27 at y=5 widening to x=2..29 at y=11..14)
    for y in range(5, 15):
        if y <= 6:
            xl, xr = 4, 27
        elif y <= 9:
            xl, xr = 3, 28
        else:
            xl, xr = 2, 29
        for x in range(xl, xr + 1):
            if y == 5 or x in (xl, xr):
                col = CR[0]
            elif y == 6:
                col = CR[6] if x <= 22 else CR[5]
            elif y == 14:
                col = CR[6] if x <= 23 else CR[5]
            elif x >= xr - 1:
                col = CR[3]
            elif x >= 23:
                col = CR[4]
            else:
                col = CR[5]
            px(img, x, y, col)

    # Subtle pale woodgrain + carved apothecary "+" cross on the bare right half of lid
    hspan(img, 24, 26, 8, CR[3])
    hspan(img, 18, 25, 12, CR[4])
    vspan(img, 22, 8, 12, CR[2])
    hspan(img, 20, 24, 10, CR[2])
    px(img, 23, 11, CR[6])  # inner bevel highlight of carved cross

    # Lid front overhang rim (y=15) & lid seam (y=16)
    hspan(img, 2, 29, 15, CR[4])
    hspan(img, 24, 28, 15, CR[3])
    px(img, 2, 15, CR[0])
    px(img, 29, 15, CR[0])
    hspan(img, 2, 29, 16, CR[0])

    # Squat coffer front body (y=17..26) + squat corner bracket feet (y=27)
    rect(img, 2, 17, 29, 26, CR[0])
    hspan(img, 2, 7, 27, CR[0])
    hspan(img, 24, 29, 27, CR[0])
    hspan(img, 8, 23, 27, SH0)  # recessed underside gap between corner feet

    for y in range(17, 26):
        for x in range(3, 29):
            if y == 17:
                col = CR[2] if x <= 20 else CR[1]  # under-lid overhang shadow
            elif x in (3, 4):
                # Left pale wood box-joint corner post
                col = CR[5] if (y % 2 == 0) else CR[3]
            elif x in (27, 28):
                # Right shaded box-joint corner post
                col = CR[2] if (y % 2 == 0) else CR[1]
            elif y == 25:
                col = CR[2] if x <= 19 else CR[1]
            elif x <= 13:
                col = CR[4] if y <= 21 else CR[3]
            elif x <= 21:
                col = CR[3] if y <= 21 else CR[2]
            else:
                col = CR[3] if y <= 19 else CR[2]
            px(img, x, y, col)

    # Woodgrain lines on pale wood front panel + corner foot fills
    hspan(img, 5, 11, 21, CR[3])
    hspan(img, 22, 26, 20, CR[2])
    hspan(img, 23, 26, 23, CR[1])
    hspan(img, 3, 6, 26, CR[3])
    hspan(img, 25, 28, 26, CR[1])

    # 3. Brass front clasp straddling the lid seam (x=12..21, y=14..24)
    # Upper hinged hasp on lid rim (x=15..18, y=14..16)
    rect(img, 15, 14, 18, 16, YL[0])
    hspan(img, 16, 17, 15, YL[4])

    # Main brass lockplate shield (x=12..21, y=16..24)
    rect(img, 12, 16, 21, 23, YL[0])
    hspan(img, 13, 20, 24, YL[0])
    px(img, 12, 23, CR[3])  # chamfered shield bottom-left corner
    px(img, 21, 23, CR[2])  # chamfered shield bottom-right corner
    px(img, 13, 23, YL[0])
    px(img, 20, 23, YL[0])

    for y in range(17, 24):
        for x in range(13, 21):
            if y == 23 and x in (13, 20):
                continue
            if x == 13 or y == 17:
                col = YL[5] if (x <= 16 and y <= 19) else YL[4]
            elif x == 20 or y == 23:
                col = YL[1] if x >= 18 else YL[2]
            elif x >= 18 and y >= 21:
                col = YL[2]
            else:
                col = YL[3]
            px(img, x, y, col)

    # Brass keyhole & corner rivet highlights on uncovered portions of clasp
    vspan(img, 19, 19, 20, YL[0])
    px(img, 18, 19, YL[4])
    px(img, 20, 18, YL[4])
    px(img, 13, 18, YL[5])

    # 4. Ridged crimson wax shell over the left half of the lid (y=4..15, x=1..17)
    # Cast shadow of raised wax shell onto the bare pale wood right half of lid
    for y in range(6, 15):
        wx_end = 15 if y <= 7 else (16 if y <= 11 else 17)
        px(img, wx_end + 1, y, CR[2] if y >= 8 else CR[3])

    # Wax shell across left half of lid (raised 1px higher than wood lid, with 3 sculpted ridges)
    for y in range(4, 16):
        if y == 4:
            xl, xr = 4, 15
        elif y <= 6:
            xl, xr = 3, 15
        elif y <= 9:
            xl, xr = 2, 16
        elif y <= 11:
            xl, xr = 1, 16
        else:
            xl, xr = 1, 17

        for x in range(xl, xr + 1):
            if y == 4 or x in (xl, xr):
                col = RD[0]
            elif y == 15:
                # Front overhanging brink of wax shell (bright wet rim above drips, dark outline in scalloped arches)
                if x in (6, 7, 12, 13):
                    col = RD[0]
                elif x in (3, 8, 9, 14, 15):
                    col = RD[4]
                else:
                    col = RD[2]
            else:
                # 3 parallel 3/4 ridges flowing front-to-back into the 3 drips:
                # Ridge 1: x=3..5 | Valley 1: x=6 | Ridge 2: x=8..10 | Valley 2: x=11..12 | Ridge 3: x=13..15
                shift = 1 if y <= 7 else 0
                rx = x - shift
                if rx in (2, 3):
                    col = RD[5] if y in (12, 13, 14) and rx == 3 else RD[4]
                elif rx == 4:
                    col = RD[3]
                elif rx in (5, 6):
                    col = RD[1] if rx == 6 else RD[2]
                elif rx in (7, 8):
                    col = RD[5] if (y in (12, 13, 14) and rx == 8) else RD[4]
                elif rx in (9, 10):
                    col = RD[3] if rx == 9 else RD[2]
                elif rx in (11, 12):
                    col = RD[1] if rx == 11 else RD[2]
                elif rx in (13, 14):
                    col = RD[5] if (y in (13, 14) and rx == 14) else (RD[4] if rx == 13 else RD[3])
                else:
                    col = RD[1]
            px(img, x, y, col)

    # Scalloped arch under-shadows between the drips at y=16
    hspan(img, 6, 7, 16, CR[1])

    # 5. Three thick crimson wax drips crossing the pale wood and brass front clasp
    # Thick Drip 1 (x=2..5, down to y=23) crossing the pale wood front panel
    for y in range(15, 23):
        px(img, 2, y, RD[0])
        px(img, 3, y, RD[5] if y == 21 else RD[4])
        px(img, 4, y, RD[3] if y in (20, 21) else (RD[1] if y == 22 else RD[2]))
        px(img, 5, y, RD[0])
    hspan(img, 3, 4, 23, RD[0])
    vspan(img, 6, 18, 22, CR[2])  # Drip 1 cast shadow on pale wood

    # Thick Drip 2 (x=8..11, down to y=25) crossing the pale wood front panel
    for y in range(15, 25):
        px(img, 8, y, RD[0])
        px(img, 9, y, RD[5] if y in (22, 23) else RD[4])
        px(img, 10, y, RD[3] if y in (21, 22) else (RD[1] if y >= 23 else RD[2]))
        px(img, 11, y, RD[0])
    hspan(img, 9, 10, 25, RD[0])
    px(img, 11, 25, CR[2])  # Drip 2 bottom-right cast shadow

    # Thick Drip 3 (x=14..17, down to y=22) crossing right over the brass front clasp
    for y in range(15, 22):
        px(img, 14, y, RD[0])
        px(img, 15, y, RD[5] if y == 20 else RD[4])
        px(img, 16, y, RD[3] if y in (19, 20) else (RD[1] if y == 21 else RD[2]))
        px(img, 17, y, RD[0])
    hspan(img, 15, 16, 22, RD[0])
    # Cast shadow from Drip 3 onto the gleaming brass clasp plate
    vspan(img, 18, 18, 21, YL[1])
    hspan(img, 16, 17, 23, YL[1])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    random.seed(1634)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bulk-chalk-nugget", (16, 16), draw_chalk_nugget()),
        ("fa-flask-shoulder-apron", (32, 48), draw_flask_shoulder_apron()),
        ("fa-wax-dipped-potion-case", (32, 32), draw_wax_dipped_potion_case()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()