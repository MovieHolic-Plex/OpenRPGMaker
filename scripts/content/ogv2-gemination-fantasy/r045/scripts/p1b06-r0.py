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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}
CLEAR = (0, 0, 0, 0)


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


def rect(
    img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]
) -> None:
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def put_row_runs(
    img: Image.Image, y: int, start_x: int, colors: list[tuple[int, int, int, int]]
) -> None:
    for i, c in enumerate(colors):
        px(img, start_x + i, y, c)


def draw_cave_waterfall_bowl() -> Image.Image:
    """32x16: Low scalloped limestone bowl holding teal cave water,
    with a missing wedge at the front where white mineral drips reach the ground."""
    img = Image.new("RGBA", (32, 16), CLEAR)
    S = RAMPS["stone"]
    T = RAMPS["teal"]
    W = RAMPS["white"]
    INK = RAMPS["ink"]

    # Ground contact shadow beneath the scalloped bowl lobes
    hline(img, 3, 5, 12, INK[0])
    hline(img, 5, 8, 13, INK[0])
    hline(img, 8, 12, 14, INK[0])
    hline(img, 9, 12, 15, INK[0])
    hline(img, 19, 22, 15, INK[0])
    hline(img, 19, 23, 14, INK[0])
    hline(img, 23, 27, 13, INK[0])
    hline(img, 26, 29, 12, INK[0])
    px(img, 29, 11, INK[0])

    # Row 1: Scalloped back rim crests (4 subtle lobes along the rear arc)
    for x1, x2 in ((7, 10), (12, 14), (17, 19), (21, 24)):
        hline(img, x1, x2, 1, S[0])

    # Row 2: Back rim limestone surface & scalloped dips
    hline(img, 4, 6, 2, S[0])
    put_row_runs(img, 2, 7, [S[6], S[6], S[5], S[5]])
    px(img, 11, 2, S[0])
    put_row_runs(img, 2, 12, [S[6], S[5], S[5]])
    hline(img, 15, 16, 2, S[0])
    put_row_runs(img, 2, 17, [S[5], S[5], S[4]])
    px(img, 20, 2, S[0])
    put_row_runs(img, 2, 21, [S[5], S[4], S[4], S[3]])
    hline(img, 25, 27, 2, S[0])

    # Row 3: Upper shoulders & back inner limestone wall touching deep cave water
    hline(img, 2, 3, 3, S[0])
    put_row_runs(img, 3, 4, [S[6], S[6], S[5]])
    put_row_runs(
        img,
        3,
        7,
        [
            S[2], T[0], T[1], S[2], S[3],
            T[1], T[1], S[2], S[4], S[3],
            T[1], T[1], S[2], S[3],
            T[0], T[0], T[0], S[1],
        ],
    )
    put_row_runs(img, 3, 25, [S[4], S[3], S[3]])
    hline(img, 28, 29, 3, S[0])

    # Row 4: Side scalloped rims & upper teal cave water pool
    px(img, 1, 4, S[0])
    put_row_runs(img, 4, 2, [S[6], S[6], S[5], S[2]])
    put_row_runs(
        img,
        4,
        6,
        [
            T[0], T[1], T[2], T[2], T[4], T[5], T[4], T[3], T[2], T[2],
            T[3], T[3], T[2], T[2], T[2], T[1], T[1], T[1], T[0], T[0],
        ],
    )
    put_row_runs(img, 4, 26, [S[1], S[4], S[3], S[2]])
    px(img, 30, 4, S[0])

    # Row 5: Glowing teal water pool with ripples drawing toward front wedge
    px(img, 1, 5, S[0])
    put_row_runs(img, 5, 2, [S[6], S[5], S[3]])
    put_row_runs(
        img,
        5,
        5,
        [
            T[1], T[2], T[3], T[3], T[3], T[3], T[4], T[4],
            T[4], T[5], T[5], T[4], T[4],
            T[3], T[4], T[3], T[2], T[2], T[2], T[1], T[1], T[0],
        ],
    )
    put_row_runs(img, 5, 27, [S[1], S[3], S[2]])
    px(img, 30, 5, S[0])

    # Row 6: Lower pool & water funneling into the broken front wedge
    px(img, 1, 6, S[0])
    put_row_runs(img, 6, 2, [S[5], S[6], S[5], S[5]])
    put_row_runs(
        img,
        6,
        6,
        [
            T[2], T[3], T[3], T[4], T[4], T[3], T[4],
            T[4], T[5], T[5], T[5], T[4], T[3],
            T[3], T[3], T[2], T[2], T[2], T[1], T[0],
        ],
    )
    put_row_runs(img, 6, 26, [S[3], S[4], S[3], S[2]])
    px(img, 30, 6, S[0])

    # Row 7: Front scalloped rim interrupted by the missing wedge (x=13..18)
    px(img, 1, 7, S[0])
    put_row_runs(img, 7, 2, [S[4], S[5], S[4]])  # Far-left lobe + crease
    put_row_runs(img, 7, 5, [S[6], S[6], S[6], S[5]])  # Left-mid scallop rim
    px(img, 9, 7, S[4])  # Scallop indent
    put_row_runs(img, 7, 10, [S[6], S[6], S[5]])  # Left-center scallop rim
    # Missing wedge spillway at x=13..18
    put_row_runs(img, 7, 13, [S[2], T[4], T[5], W[6], T[4], S[5]])
    put_row_runs(img, 7, 19, [S[5], S[5], S[4]])  # Right-center scallop rim
    px(img, 22, 7, S[3])  # Scallop indent
    put_row_runs(img, 7, 23, [S[5], S[4], S[4], S[3]])  # Right-mid scallop rim
    put_row_runs(img, 7, 27, [S[2], S[3], S[2]])  # Crease + far-right lobe
    px(img, 30, 7, S[0])

    # Row 8: Upper fluted limestone front face & foaming mineral lip in the wedge
    px(img, 1, 8, S[0])
    put_row_runs(img, 8, 2, [S[4], S[4], S[2]])  # Lobe L1 & crease x=4
    put_row_runs(img, 8, 5, [S[5], S[6], S[5], S[4]])  # Lobe L2
    px(img, 9, 8, S[2])  # Crease x=9
    put_row_runs(img, 8, 10, [S[5], S[5], S[3]])  # Lobe L3
    # Wedge notch: broken side walls + spilling teal water & white mineral crest
    put_row_runs(img, 8, 13, [S[1], W[5], T[5], W[6], W[5], S[4]])
    put_row_runs(img, 8, 19, [S[4], S[4], S[3]])  # Lobe R3
    px(img, 22, 8, S[1])  # Crease x=22
    put_row_runs(img, 8, 23, [S[4], S[3], S[3], S[2]])  # Lobe R2
    put_row_runs(img, 8, 27, [S[1], S[2], S[1]])  # Crease x=27 & Lobe R1
    px(img, 30, 8, S[0])

    # Row 9: Fluted scallops + white mineral travertine curtain forming in wedge
    px(img, 1, 9, S[0])
    put_row_runs(img, 9, 2, [S[3], S[3], S[1]])
    put_row_runs(img, 9, 5, [S[4], S[5], S[4], S[3]])
    px(img, 9, 9, S[2])
    put_row_runs(img, 9, 10, [S[5], S[4], S[2]])
    put_row_runs(img, 9, 13, [W[4], W[6], W[5], T[4], W[5], W[3]])
    put_row_runs(img, 9, 19, [S[4], S[3], S[2]])
    px(img, 22, 9, S[1])
    put_row_runs(img, 9, 23, [S[3], S[3], S[2], S[2]])
    put_row_runs(img, 9, 27, [S[1], S[2], S[1]])
    px(img, 30, 9, S[0])

    # Row 10: Outer lobes L1/R1 taper off; mineral drips cascade down the open wedge
    hline(img, 2, 3, 10, S[0])
    px(img, 4, 10, S[0])
    put_row_runs(img, 10, 5, [S[3], S[5], S[4], S[3]])
    px(img, 9, 10, S[2])
    put_row_runs(img, 10, 10, [S[4], S[4], S[1]])
    put_row_runs(img, 10, 13, [W[5], W[6], W[4], W[6], W[5], W[2]])
    put_row_runs(img, 10, 19, [S[3], S[3], S[2]])
    px(img, 22, 10, S[1])
    put_row_runs(img, 10, 23, [S[3], S[2], S[2], S[1]])
    hline(img, 27, 29, 10, S[0])

    # Row 11: Mid & center scallops + uneven white mineral drip columns
    px(img, 4, 11, S[0])
    put_row_runs(img, 11, 5, [S[2], S[4], S[3], S[2]])
    px(img, 9, 11, S[1])
    put_row_runs(img, 11, 10, [S[4], S[3], S[1]])
    put_row_runs(img, 11, 13, [W[5], W[6], W[3], W[6], W[4], W[2]])
    put_row_runs(img, 11, 19, [S[3], S[2], S[2]])
    px(img, 22, 11, S[1])
    put_row_runs(img, 11, 23, [S[2], S[2], S[1], S[1]])
    px(img, 27, 11, S[0])

    # Row 12: Scalloped bottom wave begins on L2/R2
    px(img, 5, 12, S[0])
    put_row_runs(img, 12, 6, [S[3], S[2]])
    px(img, 8, 12, S[0])
    px(img, 9, 12, S[1])
    put_row_runs(img, 12, 10, [S[3], S[2], S[0]])
    put_row_runs(img, 12, 13, [W[4], W[6], W[2], W[6], W[4], W[1]])
    put_row_runs(img, 12, 19, [S[0], S[2], S[1]])
    px(img, 22, 12, S[1])
    px(img, 23, 12, S[0])
    put_row_runs(img, 12, 24, [S[2], S[1]])
    px(img, 26, 12, S[0])

    # Row 13: L2/R2 close with S[0]; L3/R3 dip; mineral drips descend toward ground
    hline(img, 6, 7, 13, S[0])
    px(img, 9, 13, S[0])
    put_row_runs(img, 13, 10, [S[2], S[2]])
    px(img, 12, 13, S[0])
    put_row_runs(img, 13, 13, [W[2], W[5], W[0], W[6], W[3], W[0]])
    px(img, 19, 13, S[0])
    put_row_runs(img, 13, 20, [S[2], S[1]])
    px(img, 22, 13, S[0])
    hline(img, 24, 25, 13, S[0])

    # Row 14: L3/R3 bottom outlines; white mineral drips hit the cave floor
    hline(img, 10, 11, 14, S[0])
    put_row_runs(img, 14, 13, [W[0], W[6], W[4], W[6], W[4], W[0]])
    hline(img, 20, 21, 14, S[0])

    # Row 15: Mineral drip tips & small calcite floor deposit outlined in white[0]
    put_row_runs(img, 15, 13, [W[0], W[0], W[5], W[6], W[0], W[0]])

    return img


def draw_guardroom_chamber_pot() -> Image.Image:
    """32x16: Squat blue enamel chamber pot with one broad loop handle
    and a domed lid tipped back to reveal a dark crescent of the opening."""
    img = Image.new("RGBA", (32, 16), CLEAR)
    B = RAMPS["blue"]
    CW = RAMPS["coolwhite"]
    NV = RAMPS["navy"]
    INK = RAMPS["ink"]

    # Row 0: Top outline of the lid's knob
    hline(img, 11, 14, 0, B[0])

    # Row 1: Tipped-back lid knob & upper dome silhouette
    hline(img, 7, 10, 1, B[0])
    put_row_runs(img, 1, 11, [CW[4], B[5], B[3], B[2]])
    hline(img, 15, 18, 1, B[0])

    # Row 2: Glossy domed lid top (top-left specular gleam)
    hline(img, 5, 6, 2, B[0])
    put_row_runs(
        img,
        2,
        7,
        [B[4], B[5], CW[5], CW[4], B[4], B[2], B[2], B[4], B[3], B[3], B[2], B[1]],
    )
    hline(img, 19, 20, 2, B[0])

    # Row 3: Mid dome of the tipped-back blue enamel lid
    px(img, 4, 3, B[0])
    put_row_runs(
        img,
        3,
        5,
        [
            B[4], B[5], CW[4], B[5], B[4], B[4], B[4], B[3],
            B[3], B[3], B[3], B[2], B[2], B[2], B[1], B[1],
        ],
    )
    px(img, 21, 3, B[0])

    # Row 4: Lower dome & center lifted rolled rim of the tilted lid
    px(img, 4, 4, B[0])
    put_row_runs(
        img,
        4,
        5,
        [
            B[3], B[4], B[4], B[4],
            CW[4], CW[5], CW[4], CW[3], B[5], B[5], B[4], B[3],
            B[2], B[2], B[1], B[1],
        ],
    )
    px(img, 21, 4, B[0])

    # Row 5: Lid side corners resting on back rim + top of dark crescent opening
    px(img, 4, 5, B[0])
    put_row_runs(img, 5, 5, [B[3], CW[3], CW[4], CW[3]])
    # Upper arc of dark crescent interior (x=9..16)
    put_row_runs(img, 5, 9, [B[0], NV[0], NV[0], INK[0], INK[0], NV[0], NV[0], B[0]])
    put_row_runs(img, 5, 17, [B[4], B[3], B[2], B[1]])
    px(img, 21, 5, B[0])

    # Row 6: Pot flared side rim, middle of dark crescent opening, & broad handle top
    px(img, 3, 6, B[0])
    put_row_runs(img, 6, 4, [B[5], CW[4]])
    # Wide dark crescent opening (x=6..19)
    put_row_runs(
        img,
        6,
        6,
        [
            B[0], NV[0], INK[0], INK[0], INK[0], INK[0], INK[0],
            INK[0], INK[0], INK[0], NV[0], NV[0], NV[0], B[0],
        ],
    )
    put_row_runs(img, 6, 20, [B[4], B[3]])
    px(img, 22, 6, B[0])
    hline(img, 23, 28, 6, B[0])  # Broad loop handle top outline

    # Row 7: Lower curve of dark crescent opening + lit top strap of broad loop handle
    px(img, 3, 7, B[0])
    put_row_runs(img, 7, 4, [B[4], CW[4], CW[4]])
    # Lower curve of dark crescent (x=7..18)
    put_row_runs(
        img,
        7,
        7,
        [NV[0], NV[0], INK[0], INK[0], INK[0], INK[0], INK[0], NV[0], NV[0], NV[0], B[0], B[0]],
    )
    put_row_runs(img, 7, 19, [B[4], B[4], B[3]])
    # Broad handle top face catching top-left light
    put_row_runs(img, 7, 22, [B[3], B[5], CW[4], B[5], B[4], B[4], B[3]])
    px(img, 29, 7, B[0])

    # Row 8: Pot's front rolled enamel lip framing the dark crescent + handle arch
    px(img, 3, 8, B[0])
    put_row_runs(
        img,
        8,
        4,
        [
            B[3], B[4], B[5],
            CW[4], CW[4], CW[5], CW[4], CW[3], B[5], B[5], B[5], B[4], B[4], B[3], B[3],
            B[3], B[2], B[2],
        ],
    )
    put_row_runs(img, 8, 22, [B[2], B[3]])
    hline(img, 24, 26, 8, B[0])  # Inner top outline of handle loop hole
    put_row_runs(img, 8, 27, [B[4], B[4], B[2]])
    px(img, 30, 8, B[0])

    # Row 9: Slight neck crease beneath rolled lip + open loop of broad handle
    px(img, 2, 9, B[0])
    put_row_runs(
        img,
        9,
        3,
        [
            B[3], B[3], B[4], B[4], B[3], B[3], B[2], B[2], B[2], B[2],
            B[2], B[2], B[2], B[1], B[1], B[1], B[1], B[1], B[1], B[1],
        ],
    )
    px(img, 23, 9, B[0])
    # x=24..26 left CLEAR for loop hole
    px(img, 27, 9, B[0])
    put_row_runs(img, 9, 28, [B[4], B[2]])
    px(img, 30, 9, B[0])

    # Row 10: Squat rounded enamel belly swells outward with glossy specular window
    px(img, 2, 10, B[0])
    put_row_runs(
        img,
        10,
        3,
        [
            B[3], B[4], B[5], CW[5], CW[4], B[5], B[4], B[4], B[4], B[3],
            B[3], B[3], B[3], B[2], B[2], B[2], B[2], B[1], B[1], B[1],
        ],
    )
    px(img, 23, 10, B[0])
    # x=24..26 left CLEAR for loop hole
    px(img, 27, 10, B[0])
    put_row_runs(img, 10, 28, [B[3], B[2]])
    px(img, 30, 10, B[0])

    # Row 11: Widest squat belly curve + bottom inner edge of broad loop handle
    px(img, 2, 11, B[0])
    put_row_runs(
        img,
        11,
        3,
        [
            B[3], B[4], B[5], CW[4], B[5], B[5], B[4], B[4], B[3], B[3],
            B[3], B[2], B[2], B[2], B[2], B[2], B[1], B[1], B[1], B[1],
        ],
    )
    px(img, 23, 11, B[0])
    hline(img, 24, 26, 11, B[0])  # Bottom inner outline of loop hole
    put_row_runs(img, 11, 27, [B[3], B[2], B[1]])
    px(img, 30, 11, B[0])

    # Row 12: Lower belly curve + broad handle return strap attaching to pot
    px(img, 3, 12, B[0])
    put_row_runs(
        img,
        12,
        4,
        [
            B[2], B[3], B[4], B[4], B[4], B[3], B[3], B[3], B[3],
            B[2], B[2], B[2], B[1], B[1], B[1], B[1], B[1], B[1],
        ],
    )
    put_row_runs(img, 12, 22, [B[1], B[2], B[3], B[3], B[2], B[2], B[1]])
    px(img, 29, 12, B[0])

    # Row 13: Taper toward base foot + underside outline of broad handle
    px(img, 4, 13, B[0])
    put_row_runs(
        img,
        13,
        5,
        [B[1], B[2], B[3], B[3], B[2], B[2], B[2], B[2], B[2], B[1], B[1], B[1], B[1], B[1], B[1], B[1]],
    )
    px(img, 21, 13, B[0])
    hline(img, 22, 28, 13, B[0])

    # Row 14: Sturdy enamel foot ring & side contact shadows
    px(img, 4, 14, INK[0])
    hline(img, 5, 6, 14, B[0])
    put_row_runs(
        img,
        14,
        7,
        [B[1], B[2], B[2], B[2], B[1], B[1], B[1], B[1], B[1], B[1], B[1], B[0]],
    )
    hline(img, 19, 20, 14, B[0])
    hline(img, 21, 23, 14, INK[0])
    hline(img, 25, 27, 14, INK[0])

    # Row 15: Soft opaque floor contact shadow under pot base
    px(img, 5, 15, INK[0])
    hline(img, 6, 19, 15, NV[0])
    hline(img, 14, 22, 15, INK[0])

    return img


def draw_bronze_knocker_stone() -> Image.Image:
    """32x32: Thick rectangular bronze ring folding over the front edge of a low
    trapezoidal stone weight, leaving a clear square opening above the top."""
    img = Image.new("RGBA", (32, 32), CLEAR)
    G = RAMPS["ibushi"]
    BR = RAMPS["cha"]
    INK = RAMPS["ink"]

    # --- 1. Low Trapezoidal Stone Weight (y = 14..29) + Contact Shadow (y = 28..30) ---
    # Ground contact shadow (stronger on right/bottom due to top-left light)
    px(img, 29, 28, INK[0])
    px(img, 3, 29, G[0])
    hline(img, 28, 29, 29, INK[0])
    px(img, 4, 30, G[0])
    hline(img, 5, 27, 30, INK[0])
    px(img, 28, 30, G[0])

    # Exact trapezoidal outer bounds per row y=14..29 (max 1px step/row -> 4-connected outline)
    stone_bounds = {
        14: (7, 24),
        15: (6, 25),
        16: (6, 25),
        17: (5, 26),
        18: (5, 26),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (3, 28),
        23: (3, 28),
        24: (2, 29),
        25: (2, 29),
        26: (2, 29),
        27: (2, 29),
        28: (3, 28),
        29: (4, 27),
    }

    # Top-plane inner ridge x-limits (separating top plane from battered side planes)
    top_ridge = {
        15: (7, 24),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (5, 26),
        20: (5, 26),
    }

    # Front-face ridge x-limits (separating battered front face from sloped side faces)
    front_ridge = {
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (4, 27),
        26: (4, 27),
        27: (4, 27),
        28: (4, 27),
    }

    for y, (lx, rx) in stone_bounds.items():
        if y in (14, 29):
            hline(img, lx, rx, y, G[0])
            continue

        px(img, lx, y, G[0])
        px(img, rx, y, G[0])

        if 15 <= y <= 19:
            tl, tr = top_ridge[y]
            for x in range(lx + 1, rx):
                if x < tl:
                    # Sloped left side face
                    px(img, x, y, G[4])
                elif x > tr:
                    # Sloped right side face in shadow
                    px(img, x, y, G[2])
                else:
                    # Horizontal top plane (37.5% of stone height), lit from top-left
                    if x == tl or (y == 15 and x < 18):
                        px(img, x, y, G[7] if x < 11 else G[6])
                    elif x < 16:
                        px(img, x, y, G[6])
                    elif x < 22:
                        px(img, x, y, G[5])
                    else:
                        px(img, x, y, G[4])

        elif y == 20:
            # Crisp chamfered front edge separating top plane from front face
            tl, tr = top_ridge[y]
            for x in range(lx + 1, rx):
                if x < tl:
                    px(img, x, y, G[5])
                elif x > tr:
                    px(img, x, y, G[2])
                elif x < 15:
                    px(img, x, y, G[7])
                elif x < 22:
                    px(img, x, y, G[6])
                else:
                    px(img, x, y, G[4])

        else:
            # y = 21..28: Battered trapezoidal front face & sloped left/right side faces
            fl, fr = front_ridge[y]
            for x in range(lx + 1, rx):
                if x < fl:
                    # Lit sloped left side wing
                    px(img, x, y, G[5] if x == fl - 1 else G[4])
                elif x > fr:
                    # Dark sloped right side wing
                    px(img, x, y, G[1] if x > fr + 1 or y > 25 else G[2])
                elif x == fl:
                    # Crisp front-left corner ridge highlight
                    px(img, x, y, G[5] if y < 26 else G[4])
                elif x == fr:
                    # Front-right corner ridge
                    px(img, x, y, G[2] if y < 26 else G[1])
                else:
                    # Main battered front face shading (top-left to bottom-right)
                    val = 4 if (x + y < 35) else (3 if (x + y < 44) else 2)
                    if y == 28:
                        val = max(1, val - 1)
                    px(img, x, y, G[val])

    # Carved masonry texture & chiseled weight marks on the stone block
    hline(img, 13, 18, 17, G[4])  # Shallow chiseled groove on top plane between rails
    hline(img, 13, 18, 18, G[6])  # Lit lower bevel of top groove
    px(img, 6, 17, G[7])
    px(img, 15, 15, G[5])
    # Chiseled horizontal datum line & masonry pits on lower front corners
    hline(img, 6, 7, 25, G[2])
    hline(img, 6, 7, 26, G[5])
    hline(img, 24, 25, 25, G[1])
    hline(img, 24, 25, 26, G[3])
    px(img, 14, 22, G[2])
    px(img, 15, 22, G[4])
    px(img, 18, 23, G[2])

    # Recessed dark sockets on top plane & cast shadows from the bronze ring
    for sx in (7, 12, 19, 24):
        px(img, sx, 15, G[1])
    # Shadow cast to the right on top plane by horizontal ring segments
    vline(img, 12, 16, 19, G[3])
    vline(img, 24, 16, 19, G[2])
    px(img, 12, 20, G[4])
    px(img, 24, 20, G[2])
    # Shadow cast down-right onto front stone face by vertical & bottom bronze bars
    vline(img, 12, 21, 23, G[1])
    vline(img, 24, 21, 28, G[1])
    hline(img, 9, 24, 28, G[0])
    hline(img, 10, 22, 28, G[1])

    # --- 2. Thick Rectangular Bronze Ring (x = 8..23, y = 2..27) ---
    # Leaves an exact 8x8 clear transparent square opening at x=12..19, y=6..13
    # directly above the stone's top-back edge (y=14).

    # Top horizontal bar (y = 2..5, x = 8..23)
    hline(img, 8, 23, 2, BR[0])
    px(img, 8, 3, BR[0])
    put_row_runs(
        img,
        3,
        9,
        [BR[7], BR[7], BR[7], BR[6], BR[6], BR[6], BR[6], BR[6], BR[5], BR[5], BR[5], BR[5], BR[4], BR[3]],
    )
    px(img, 23, 3, BR[0])

    px(img, 8, 4, BR[0])
    put_row_runs(
        img,
        4,
        9,
        [BR[6], BR[5], BR[5], BR[5], BR[5], BR[4], BR[4], BR[4], BR[4], BR[4], BR[3], BR[3], BR[4], BR[3]],
    )
    px(img, 23, 4, BR[0])

    px(img, 8, 5, BR[0])
    put_row_runs(img, 5, 9, [BR[6], BR[5]])
    hline(img, 11, 20, 5, BR[0])  # Top border of the 8x8 clear square opening
    put_row_runs(img, 5, 21, [BR[5], BR[3]])
    px(img, 23, 5, BR[0])

    # Upright vertical side rails above the stone (y = 6..14)
    # Center x = 12..19, y = 6..13 remains untouched CLEAR (8x8 square opening!)
    for y in range(6, 15):
        # Left upright post (x = 8..11)
        px(img, 8, y, BR[0])
        px(img, 9, y, BR[7] if y <= 7 else (BR[6] if y <= 12 else BR[5]))
        px(img, 10, y, BR[5] if y <= 11 else BR[4])
        px(img, 11, y, BR[0])

        # Right upright post (x = 20..23)
        px(img, 20, y, BR[0])
        px(img, 21, y, BR[5] if y <= 12 else BR[4])
        px(img, 22, y, BR[3] if y <= 12 else BR[2])
        px(img, 23, y, BR[0])

    # Concave bend at y = 15 where upright posts seat & angle forward onto stone top
    put_row_runs(img, 15, 8, [BR[0], BR[3], BR[2], BR[0]])
    put_row_runs(img, 15, 20, [BR[0], BR[3], BR[2], BR[0]])

    # Horizontal rails running forward across the sky-facing stone top plane (y = 16..19)
    for y in range(16, 20):
        put_row_runs(img, y, 8, [BR[0], BR[7], BR[6], BR[0]])
        put_row_runs(img, y, 20, [BR[0], BR[6], BR[5], BR[0]])

    # Bright 90-degree convex fold over the front edge of the stone weight (y = 20)
    put_row_runs(img, 20, 8, [BR[0], BR[7], BR[7], BR[0]])
    put_row_runs(img, 20, 20, [BR[0], BR[7], BR[6], BR[0]])

    # Vertical rails dropping down the front face of the stone weight (y = 21..23)
    for y in range(21, 24):
        put_row_runs(img, y, 8, [BR[0], BR[5], BR[4], BR[0]])
        put_row_runs(img, y, 20, [BR[0], BR[4], BR[3], BR[0]])

    # Heavy bottom horizontal bronze knocker bar across the front face (y = 24..27)
    px(img, 8, 24, BR[0])
    put_row_runs(img, 24, 9, [BR[5], BR[4]])
    hline(img, 11, 20, 24, BR[0])
    put_row_runs(img, 24, 21, [BR[4], BR[3]])
    px(img, 23, 24, BR[0])

    # Row 25: Top bevel of bottom bar catching top-left light
    px(img, 8, 25, BR[0])
    put_row_runs(
        img,
        25,
        9,
        [BR[5], BR[6], BR[6], BR[7], BR[7], BR[6], BR[6], BR[6], BR[5], BR[5], BR[5], BR[4], BR[4], BR[3]],
    )
    px(img, 23, 25, BR[0])

    # Row 26: Shaded front face of bottom bronze bar
    px(img, 8, 26, BR[0])
    put_row_runs(
        img,
        26,
        9,
        [BR[4], BR[4], BR[4], BR[4], BR[4], BR[3], BR[3], BR[3], BR[3], BR[3], BR[2], BR[2], BR[2], BR[2]],
    )
    px(img, 23, 26, BR[0])

    # Row 27: Bottom outline of bronze ring
    hline(img, 8, 23, 27, BR[0])

    return img


def validate_sprite(sprite_id: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-waterfall-bowl", (32, 16), draw_cave_waterfall_bowl()),
        ("fa-guardroom-chamber-pot", (32, 16), draw_guardroom_chamber_pot()),
        ("fa-bronze-knocker-stone", (32, 32), draw_bronze_knocker_stone()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()