import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, col)


def frect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, col)


def orect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    hline(img, x1, x2, y1, col)
    hline(img, x1, x2, y2, col)
    vline(img, x1, y1, y2, col)
    vline(img, x2, y1, y2, col)


def validate_image(img: Image.Image, name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode must be RGBA, got {img.mode}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: semi-transparent pixel at ({x},{y}) alpha={a}")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: illegal color ({r},{g},{b}) at ({x},{y})")


def draw_folio_press() -> Image.Image:
    """
    fa-folio-press: 32x32 px.
    Two stout oak screws with wing-shaped handles rise above a broad pressing board,
    with red and blue folio covers protruding between the jaws at the front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    oak = PAL["cedar"]      # warm stout oak [0..6]
    dk_oak = PAL["wood"]    # darker structural oak [0..6]
    red = PAL["red"]        # red folio cover [0..5]
    blue = PAL["blue"]      # blue folio cover [0..5]
    cream = PAL["cream"]    # paper pages [0..6]
    gold = PAL["yellow"]    # brass corners / gilding [0..5]
    shad = PAL["asphalt"]   # soft opaque ground contact shadow

    # 1. Soft opaque contact shadow under the heavy base
    hline(img, 3, 28, 30, shad[1])
    hline(img, 2, 29, 29, shad[0])
    hline(img, 4, 27, 31, shad[2])

    # 2. Lower base bed / bottom jaw (broad oak table block in 3/4 top-down)
    # Foot blocks left & right
    frect(img, 3, 27, 8, 29, dk_oak[2])
    orect(img, 3, 27, 8, 29, dk_oak[0])
    hline(img, 4, 7, 27, dk_oak[4])

    frect(img, 23, 27, 28, 29, dk_oak[1])
    orect(img, 23, 27, 28, 29, dk_oak[0])
    hline(img, 24, 27, 27, dk_oak[3])

    # Lower jaw top plane (y=21..23) & front face (y=24..27)
    # Slight perspective: back wider/narrower shifted cleanly, broad rectangular 3/4 slab
    frect(img, 2, 21, 29, 23, oak[4])
    hline(img, 3, 28, 21, oak[0])
    hline(img, 3, 28, 22, oak[5])
    vline(img, 2, 22, 27, oak[0])
    vline(img, 29, 22, 27, oak[0])
    # Front thickness of bottom jaw
    frect(img, 3, 24, 28, 26, dk_oak[4])
    hline(img, 3, 28, 24, oak[5])  # top-front bevel catchlight
    hline(img, 3, 28, 25, dk_oak[4])
    hline(img, 3, 28, 26, dk_oak[2])
    hline(img, 2, 29, 27, dk_oak[0])
    # Wood grain accents on lower jaw front
    px(img, 6, 25, dk_oak[5])
    px(img, 7, 25, dk_oak[5])
    px(img, 14, 25, dk_oak[3])
    px(img, 21, 25, dk_oak[3])
    px(img, 26, 25, dk_oak[2])

    # 3. Protruding Red and Blue Folios between the jaws (y=17..24, jutting forward over lower jaw)
    # Lower Blue Folio (left-center to right, protruding forward to y=24)
    # Blue cover bottom edge & pages
    frect(img, 7, 20, 25, 23, blue[2])
    orect(img, 6, 20, 26, 23, blue[0])
    # Top visible lip of blue folio protruding at right/front
    hline(img, 7, 25, 20, blue[4])
    hline(img, 16, 25, 21, blue[3])
    # Cream page block sandwiched inside blue folio
    hline(img, 8, 24, 22, cream[5])
    hline(img, 18, 24, 22, cream[3])
    px(img, 7, 22, gold[3])   # gilt corner clasp
    px(img, 25, 22, gold[2])
    hline(img, 7, 25, 23, blue[1])

    # Upper Red Folio (shifted slightly left, protruding prominently at front y=17..21)
    frect(img, 5, 17, 22, 20, red[3])
    orect(img, 5, 17, 22, 21, red[0])
    # Protruding top cover plane of red folio (catching light before going under upper board)
    hline(img, 6, 21, 17, red[4])
    hline(img, 6, 15, 18, red[5])
    hline(img, 16, 21, 18, red[3])
    # Gold tooled border / clasp on red folio cover
    px(img, 7, 18, gold[4])
    px(img, 11, 18, gold[4])
    px(img, 15, 18, gold[3])
    px(img, 20, 18, gold[3])
    # Cream page edge of red folio
    hline(img, 6, 21, 19, cream[6])
    hline(img, 16, 21, 19, cream[4])
    # Bottom red board edge
    hline(img, 6, 21, 20, red[2])

    # 4. Broad Upper Pressing Board (Platen) in crisp 3/4 top-down view!
    # Top plane: y=10..15 (6px tall -> generous 3/4 top surface!), x=3..28
    # Front face: y=16..18 (3px thick stout oak platen)
    frect(img, 3, 10, 28, 15, oak[4])
    # Top outline & perspective bevel
    hline(img, 4, 27, 9, dk_oak[0])
    px(img, 3, 10, dk_oak[0])
    px(img, 28, 10, dk_oak[0])
    vline(img, 2, 11, 17, dk_oak[0])
    vline(img, 29, 11, 17, dk_oak[0])

    # Top-left lighting gradient & wood grain across the broad pressing board top plane
    hline(img, 4, 27, 10, oak[5])
    hline(img, 4, 18, 11, oak[6])
    hline(img, 19, 27, 11, oak[4])
    hline(img, 3, 16, 12, oak[5])
    hline(img, 17, 28, 12, oak[4])
    hline(img, 3, 22, 13, oak[4])
    hline(img, 23, 28, 13, oak[3])
    hline(img, 3, 28, 14, oak[4])
    # Oak plank grain lines on top surface
    hline(img, 5, 11, 12, oak[3])
    hline(img, 14, 20, 13, oak[3])
    hline(img, 21, 26, 11, oak[3])
    # Front bevel highlight of pressing board
    hline(img, 3, 25, 15, oak[6])
    hline(img, 26, 28, 15, oak[5])

    # Front thickness of pressing board (y=16..17, bottom outline y=18 where visible or casting shadow on folios)
    hline(img, 3, 28, 16, dk_oak[5])
    hline(img, 20, 28, 16, dk_oak[4])
    hline(img, 3, 28, 17, dk_oak[3])
    hline(img, 3, 5, 18, dk_oak[0])
    hline(img, 22, 28, 18, dk_oak[0])
    # Cast shadow from upper jaw onto folio tops
    hline(img, 6, 21, 17, red[1])

    # Cross-batten / guide bridge beam or heavy wooden collars mounted on pressing board around screws
    for cx in (9, 22):
        # Stout octagonal wooden collar / thrust block on top of pressing board
        frect(img, cx - 3, 11, cx + 3, 13, dk_oak[4])
        hline(img, cx - 2, cx + 2, 10, dk_oak[0])
        hline(img, cx - 2, cx + 2, 14, dk_oak[0])
        vline(img, cx - 3, 11, 13, dk_oak[0])
        vline(img, cx + 3, 11, 13, dk_oak[0])
        hline(img, cx - 2, cx + 1, 11, oak[5])
        hline(img, cx - 2, cx + 2, 13, dk_oak[2])

    # Side vertical guide posts framing the left & right edges between lower jaw and upper board
    # Left post (x=3..4, y=18..21)
    vline(img, 2, 18, 21, dk_oak[0])
    vline(img, 3, 18, 21, oak[4])
    vline(img, 4, 18, 21, dk_oak[2])
    vline(img, 5, 19, 20, dk_oak[0])
    # Right post (x=27..28, y=18..21)
    vline(img, 26, 19, 20, dk_oak[0])
    vline(img, 27, 18, 21, oak[3])
    vline(img, 28, 18, 21, dk_oak[2])
    vline(img, 29, 18, 21, dk_oak[0])

    # 5. Two Stout Oak Screws rising above the pressing board with Wing-Shaped Handles!
    for idx, cx in enumerate((9, 22)):
        # Stout threaded oak screw column (x = cx-2 .. cx+2, y = 2 .. 12)
        for sy in range(5, 13):
            px(img, cx - 2, sy, dk_oak[0])
            px(img, cx + 2, sy, dk_oak[0])
            if sy % 2 == 0:
                # Thread crest (wider, lighter)
                px(img, cx - 1, sy, oak[6])
                px(img, cx, sy, oak[4])
                px(img, cx + 1, sy, dk_oak[3])
            else:
                # Thread root (recessed, darker diagonal spiral cue)
                px(img, cx - 1, sy, dk_oak[4])
                px(img, cx, sy, dk_oak[2])
                px(img, cx + 1, sy, dk_oak[1])

        # Wing-shaped wooden nut / handle near top of each screw (flaring out left and right!)
        # Wing spans cx-6 to cx+6, y=3..7, curving gracefully upwards like classic wing handles
        # Left wing
        frect(img, cx - 5, 4, cx - 2, 6, oak[4])
        px(img, cx - 6, 3, dk_oak[0])
        px(img, cx - 6, 4, dk_oak[0])
        px(img, cx - 6, 5, dk_oak[0])
        hline(img, cx - 5, cx - 3, 2, dk_oak[0])
        px(img, cx - 2, 3, dk_oak[0])
        # Left wing flare highlight (top plane of wing)
        hline(img, cx - 5, cx - 3, 3, oak[6])
        px(img, cx - 5, 4, oak[6])
        px(img, cx - 4, 4, oak[5])
        px(img, cx - 3, 4, oak[5])
        # Left wing lower contour & underside shading
        hline(img, cx - 5, cx - 3, 5, dk_oak[4])
        px(img, cx - 5, 6, dk_oak[0])
        hline(img, cx - 4, cx - 2, 6, dk_oak[0])

        # Right wing
        frect(img, cx + 2, 4, cx + 5, 6, oak[3])
        px(img, cx + 6, 3, dk_oak[0])
        px(img, cx + 6, 4, dk_oak[0])
        px(img, cx + 6, 5, dk_oak[0])
        hline(img, cx + 3, cx + 5, 2, dk_oak[0])
        px(img, cx + 2, 3, dk_oak[0])
        # Right wing top highlight (slightly shaded compared to left wing)
        hline(img, cx + 3, cx + 5, 3, oak[5])
        px(img, cx + 3, 4, oak[4])
        px(img, cx + 4, 4, oak[4])
        px(img, cx + 5, 4, oak[3])
        # Right wing underside
        hline(img, cx + 3, cx + 5, 5, dk_oak[2])
        hline(img, cx + 2, cx + 5, 6, dk_oak[0])

        # Central hub & screw finial cap rising 1-2px above the wing hub
        frect(img, cx - 1, 2, cx + 1, 5, oak[4])
        hline(img, cx - 1, cx + 1, 1, dk_oak[0])
        px(img, cx - 2, 2, dk_oak[0])
        px(img, cx + 2, 2, dk_oak[0])
        px(img, cx - 1, 2, oak[6])
        px(img, cx, 2, oak[5])
        px(img, cx + 1, 2, oak[3])
        px(img, cx - 1, 3, oak[5])
        px(img, cx, 3, oak[4])
        px(img, cx + 1, 3, dk_oak[3])
        hline(img, cx - 1, cx + 1, 5, dk_oak[2])
        hline(img, cx - 1, cx + 1, 6, dk_oak[0])

    return img


def draw_sedan_chair() -> Image.Image:
    """
    fa-sedan-chair: 48x32 px.
    An open blue velvet sedan chair rests on two long gilt carrying poles,
    with a scalloped back above its cushion and a carved shell on the front apron.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    velvet = PAL["blue"]     # rich royal blue velvet [0..5]
    navy = PAL["navy"]       # deep shadow velvet [0..5]
    gilt = PAL["yellow"]     # carved gilt wood & poles [0..5]
    bronze = PAL["straw"]    # muted gold/shadow gilt [0..5]
    wood = PAL["darkwood"]   # dark structural underframe / feet [0..5]
    shad = PAL["asphalt"]    # contact shadow [0..5]

    # Orientation: 3/4 top-down view facing slightly forward-down!
    # To showcase ALL key features simultaneously and unmistakably at 48x32:
    # - Two long gilt carrying poles running horizontally-diagonally or horizontally across the full 48px width
    #   (back pole slightly higher in 3/4 depth y=18..20, front pole lower in 3/4 depth y=23..25, extending out left x=1..13 & right x=34..46!)
    # - Central open sedan chair body (x=13..34, y=2..29) facing front-down in strict 3/4 top-down:
    #   * Tall scalloped blue-velvet & gilt-crested backrest at the back (y=2..14), clearly showing 3 lush scallops above the seat!
    #   * Open scrolled side armrests (left x=13..16, right x=31..34) showing top velvet pads in 3/4 perspective
    #   * Plump tufted blue velvet seat cushion top plane clearly visible (x=16..31, y=13..19 — large 3/4 top plane!)
    #   * Front apron below the cushion (x=15..32, y=20..27) richly framed in gilt with a prominent carved gilt scallop SHELL motif centered on the front apron!
    #   * Four short cabriole gilt/wood legs resting on the ground (y=27..30) with soft contact shadow.

    # 1. Soft opaque contact shadow under the chair legs & beneath low poles
    frect(img, 13, 29, 34, 30, shad[1])
    hline(img, 15, 32, 31, shad[2])
    hline(img, 4, 12, 28, shad[2])
    hline(img, 35, 43, 28, shad[2])

    # 2. Rear Gilt Carrying Pole (further back in 3/4 depth: y=16..18, extending x=2..45)
    hline(img, 3, 44, 15, gilt[0])
    hline(img, 3, 44, 16, gilt[4])
    hline(img, 3, 44, 17, gilt[2])
    hline(img, 3, 44, 18, gilt[0])
    # Turned gilt finial tips on rear pole ends (x=1..3 and x=44..46)
    frect(img, 1, 15, 2, 18, gilt[0])
    px(img, 2, 16, gilt[5])
    px(img, 2, 17, gilt[3])
    frect(img, 45, 15, 46, 18, gilt[0])
    px(img, 45, 16, gilt[4])
    px(img, 45, 17, gilt[2])
    # Pole grip wraps (leather/crimson grips near ends)
    frect(img, 5, 16, 7, 17, wood[3])
    frect(img, 40, 16, 42, 17, wood[3])

    # 3. Scalloped Backrest (x=15..32, y=2..14) rising behind the seat cushion
    # Three distinct rounded scallops across the top: left (16..20), tall center (21..26), right (27..31)
    scallop_top = {
        16: 5, 17: 4, 18: 3, 19: 4, 20: 5,
        21: 4, 22: 2, 23: 2, 24: 2, 25: 2, 26: 4,
        27: 5, 28: 4, 29: 3, 30: 4, 31: 5,
    }
    # Outer gilt carved crest frame around scalloped back
    for x in range(15, 33):
        if x == 15 or x == 32:
            vline(img, x, 6, 14, gilt[0])
        else:
            ty = scallop_top[x]
            px(img, x, ty - 1, gilt[0])
            # Gilt carved molding rim (2px thick in 3/4 view showing top edge + front rim)
            px(img, x, ty, gilt[5] if x < 26 else gilt[4])
            px(img, x, ty + 1, gilt[3] if x < 26 else gilt[2])
            # Blue velvet upholstered backrest panel below gilt crest down to cushion (y=ty+2 .. 13)
            for y in range(ty + 2, 14):
                if x <= 17:
                    col = velvet[4]
                elif x >= 30:
                    col = navy[2]
                elif y < ty + 4:
                    col = velvet[4]
                elif y > 11:
                    col = navy[2]
                else:
                    col = velvet[3]
                px(img, x, y, col)

    # Side gilt stiles of backrest
    vline(img, 14, 7, 14, gilt[0])
    vline(img, 15, 6, 14, gilt[4])
    vline(img, 32, 6, 14, gilt[2])
    vline(img, 33, 7, 14, gilt[0])

    # Diamond button-tufting highlights & folds on blue velvet backrest
    for tx, ty in ((19, 8), (23, 7), (24, 7), (28, 8), (21, 10), (26, 10)):
        px(img, tx, ty, navy[1])
        px(img, tx, ty - 1, velvet[5])

    # Top-center gilt shell/fleur ornament on tallest scallop crest
    px(img, 23, 2, gilt[5])
    px(img, 24, 2, gilt[5])
    px(img, 23, 3, gilt[4])
    px(img, 24, 3, gilt[3])

    # 4. Plump Blue Velvet Seat Cushion (strict 3/4 top plane y=13..19, front roll y=19..20)
    # Cushion sits between the open side arms (x=16..31)
    frect(img, 16, 13, 31, 18, velvet[3])
    hline(img, 16, 31, 12, navy[0])  # crease at base of backrest
    # Cushion top-left highlight & plush rounded volume
    frect(img, 17, 13, 27, 15, velvet[4])
    hline(img, 18, 25, 14, velvet[5])
    # Cushion button tufts / piping on top plane
    px(img, 20, 15, velvet[2])
    px(img, 21, 15, velvet[5])
    px(img, 26, 15, velvet[2])
    px(img, 27, 15, velvet[4])
    px(img, 23, 16, velvet[2])
    px(img, 24, 16, velvet[5])
    # Right/back shading on cushion
    vline(img, 30, 13, 18, velvet[2])
    vline(img, 31, 13, 18, navy[2])
    # Plump front bullnose roll of velvet cushion overhanging apron slightly (y=18..20)
    hline(img, 16, 29, 18, velvet[5])
    hline(img, 16, 31, 19, velvet[3])
    hline(img, 27, 31, 19, velvet[2])
    hline(img, 16, 31, 20, velvet[0])
    # Gold piping cord trim along cushion front seam
    for gx in range(17, 31, 2):
        px(img, gx, 20, gilt[3])

    # 5. Open Side Armrests & Gilt Scroll Supports (Left x=12..16, Right x=31..35)
    # Left armrest (3/4 top velvet pad sloping forward y=11..16, gilt scroll front post y=16..22)
    frect(img, 13, 11, 15, 15, velvet[4])
    vline(img, 12, 11, 21, velvet[0])
    vline(img, 16, 12, 17, velvet[0])
    hline(img, 13, 15, 10, velvet[0])
    px(img, 13, 11, velvet[5])
    px(img, 14, 12, velvet[5])
    px(img, 13, 13, velvet[5])
    # Left arm gilt front scroll knuckle & bracket holding pole
    frect(img, 13, 16, 15, 21, gilt[4])
    vline(img, 12, 16, 22, gilt[0])
    vline(img, 16, 16, 21, gilt[0])
    px(img, 13, 16, gilt[5])
    px(img, 14, 16, gilt[5])
    px(img, 14, 18, gilt[2])
    px(img, 13, 20, gilt[3])

    # Right armrest (top velvet pad y=11..16, gilt scroll front post y=16..22)
    frect(img, 32, 11, 34, 15, velvet[3])
    vline(img, 31, 12, 17, velvet[0])
    vline(img, 35, 11, 21, velvet[0])
    hline(img, 32, 34, 10, velvet[0])
    px(img, 32, 11, velvet[4])
    px(img, 33, 12, velvet[4])
    vline(img, 34, 12, 15, navy[2])
    # Right arm gilt front scroll knuckle
    frect(img, 32, 16, 34, 21, gilt[3])
    vline(img, 31, 16, 21, gilt[0])
    vline(img, 35, 16, 22, gilt[0])
    px(img, 32, 16, gilt[4])
    px(img, 33, 18, gilt[1])
    px(img, 34, 20, gilt[2])

    # 6. Front Gilt Carrying Pole (in foreground 3/4 depth: y=22..25, extending x=1..46!)
    # Passes cleanly through iron/gilt pole brackets mounted on the chair's lower side frames
    hline(img, 2, 13, 22, gilt[0])
    hline(img, 34, 45, 22, gilt[0])
    hline(img, 2, 13, 23, gilt[5])
    hline(img, 34, 45, 23, gilt[4])
    hline(img, 2, 13, 24, gilt[3])
    hline(img, 34, 45, 24, gilt[2])
    hline(img, 2, 13, 25, gilt[0])
    hline(img, 34, 45, 25, gilt[0])

    # Turned gilt finial knobs on front carrying pole ends (x=0..2 and x=45..47)
    frect(img, 0, 22, 2, 25, gilt[0])
    px(img, 1, 23, gilt[5])
    px(img, 2, 23, gilt[5])
    px(img, 1, 24, gilt[3])
    frect(img, 45, 22, 47, 25, gilt[0])
    px(img, 45, 23, gilt[4])
    px(img, 46, 23, gilt[4])
    px(img, 46, 24, gilt[2])
    # Leather handle grips on front pole ends
    frect(img, 5, 23, 8, 24, wood[4])
    hline(img, 5, 8, 24, wood[2])
    frect(img, 39, 23, 42, 24, wood[3])
    hline(img, 39, 42, 24, wood[1])

    # Gilt side bracket loops clamping front pole to chair sides (x=12..14 and x=33..35)
    orect(img, 12, 21, 15, 26, gilt[0])
    frect(img, 13, 22, 14, 25, gilt[4])
    px(img, 13, 22, gilt[5])
    orect(img, 32, 21, 35, 26, gilt[0])
    frect(img, 33, 22, 34, 25, gilt[3])
    px(img, 33, 22, gilt[4])

    # 7. Front Apron with Carved Shell Motif (x=15..32, y=21..27)
    # Blue velvet / dark gilt recessed apron background framed by scalloped gilt molding
    frect(img, 15, 21, 32, 26, navy[2])
    vline(img, 15, 21, 27, gilt[0])
    vline(img, 32, 21, 27, gilt[0])
    hline(img, 16, 31, 21, gilt[3])  # upper gilt rail under cushion
    # Shaped Rococo lower gilt apron molding curving down to central shell (y=26..28)
    hline(img, 16, 19, 26, gilt[3])
    hline(img, 16, 19, 27, gilt[0])
    hline(img, 28, 31, 26, gilt[2])
    hline(img, 28, 31, 27, gilt[0])
    # Gilt scrollwork flanking the central shell
    px(img, 17, 23, gilt[4])
    px(img, 18, 24, gilt[4])
    px(img, 19, 24, gilt[3])
    px(img, 30, 23, gilt[3])
    px(img, 29, 24, gilt[3])
    px(img, 28, 24, gilt[2])

    # Prominent Carved Gilt Scallop SHELL centered on the front apron (x=20..27, y=21..28)!
    # Fan-shaped fluted shell radiating upwards & outwards from hinge base at (23..24, 27)
    # Dark outline around carved shell medallion
    hline(img, 21, 26, 21, gilt[0])
    px(img, 20, 22, gilt[0])
    px(img, 19, 23, gilt[0])
    px(img, 19, 24, gilt[0])
    px(img, 20, 25, gilt[0])
    px(img, 20, 26, gilt[0])
    px(img, 21, 27, gilt[0])
    hline(img, 22, 25, 28, gilt[0])
    px(img, 26, 27, gilt[0])
    px(img, 27, 26, gilt[0])
    px(img, 27, 25, gilt[0])
    px(img, 28, 24, gilt[0])
    px(img, 28, 23, gilt[0])
    px(img, 27, 22, gilt[0])

    # Shell body fill with radiating fluted ribs (alternating bright gilt[5]/gilt[4] and shadowed gilt[2]/bronze[2])
    frect(img, 21, 22, 26, 26, gilt[3])
    vline(img, 20, 23, 24, gilt[4])
    vline(img, 27, 23, 24, gilt[2])
    hline(img, 22, 25, 27, gilt[3])
    # Radiating shell flutes:
    # Leftmost rib (bright catchlight)
    px(img, 20, 23, gilt[5])
    px(img, 21, 24, gilt[5])
    px(img, 22, 25, gilt[4])
    # Groove 1
    px(img, 21, 22, gilt[2])
    px(img, 22, 24, bronze[2])
    # Left-center rib
    px(img, 22, 22, gilt[5])
    px(img, 22, 23, gilt[5])
    px(img, 23, 24, gilt[4])
    px(img, 23, 25, gilt[4])
    # Center groove
    px(img, 23, 22, bronze[2])
    px(img, 23, 23, gilt[2])
    px(img, 24, 25, bronze[2])
    # Right-center rib
    px(img, 24, 22, gilt[5])
    px(img, 24, 23, gilt[4])
    px(img, 24, 24, gilt[4])
    # Groove 2
    px(img, 25, 22, gilt[2])
    px(img, 25, 24, bronze[2])
    # Rightmost rib
    px(img, 26, 22, gilt[4])
    px(img, 26, 23, gilt[4])
    px(img, 25, 25, gilt[3])
    # Shell hinge pearl at bottom center
    px(img, 23, 26, gilt[5])
    px(img, 24, 26, gilt[4])
    px(img, 23, 27, gilt[3])
    px(img, 24, 27, gilt[2])

    # 8. Four Short Cabriole Gilt Feet resting on ground (front pair y=26..30, rear peeking pair y=25..28)
    # Rear peeking legs (darker bronze/gilt)
    frect(img, 12, 26, 13, 28, gilt[1])
    px(img, 11, 27, gilt[0])
    px(img, 12, 28, gilt[0])
    frect(img, 34, 26, 35, 28, gilt[1])
    px(img, 36, 27, gilt[0])
    px(img, 35, 28, gilt[0])

    # Front left cabriole leg (x=14..16, y=26..30)
    frect(img, 14, 27, 16, 29, gilt[4])
    vline(img, 13, 27, 29, gilt[0])
    vline(img, 17, 27, 29, gilt[0])
    hline(img, 14, 16, 30, gilt[0])
    px(img, 14, 27, gilt[5])
    px(img, 14, 28, gilt[5])
    px(img, 16, 29, gilt[2])

    # Front right cabriole leg (x=31..33, y=26..30)
    frect(img, 31, 27, 33, 29, gilt[3])
    vline(img, 30, 27, 29, gilt[0])
    vline(img, 34, 27, 29, gilt[0])
    hline(img, 31, 33, 30, gilt[0])
    px(img, 31, 27, gilt[4])
    px(img, 33, 28, gilt[1])
    px(img, 33, 29, gilt[1])

    return img


def draw_court_virginal() -> Image.Image:
    """
    fa-court-virginal: 48x32 px.
    A walnut virginal stands on four turned legs, with its broad lid propped
    above a gold soundboard and alternating ivory and black keys across the front.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    walnut = PAL["wood"]      # rich dark walnut case [0..6]
    dk_wal = PAL["darkwood"]  # deep walnut outlines & turnings [0..5]
    inlay = PAL["cedar"]      # warm inner lid marquetry / prop stick [0..6]
    gold = PAL["yellow"]      # gilded soundboard & rose [0..5]
    straw = PAL["straw"]      # soundboard stringing / subtle gold shading [0..5]
    ivory = PAL["cream"]      # natural ivory keys [0..6]
    red = PAL["red"]          # red velvet keywell felting [0..5]
    shad = PAL["asphalt"]     # soft contact shadow [0..5]

    # Geometry layout (48x32, strict 3/4 top-down view):
    # - Soft shadow & 4 turned walnut stand legs with stretcher bar: y=21..30 (x=4..43)
    #   Rear legs at x=6..8 & x=39..41 (peeking slightly higher y=20..28 in 3/4 perspective!)
    #   Front legs at x=3..6 & x=41..44 (y=22..30)
    # - Rectangular Walnut Case Body: x=2..45
    #   * Propped Broad Lid: rises diagonally above the open top!
    #     Hinged along the back edge (y=9, x=4..43), opening upwards toward the front-left/top (y=1..9),
    #     revealing its rich warm decorative underside & propped open on the right by a slender wooden prop stick!
    #   * Open Top Plane of the Virginal (y=10..16, x=3..44 — generous 7px deep 3/4 top plane!):
    #     - Gold Soundboard filling the interior (with horizontal strings, diagonal bridge, and gilded Tudor rose soundhole!)
    #     - Recessed Keyboard Well across the front-center/left of the top plane (x=7..33, y=13..17):
    #       crisp alternating ivory natural keys and dark wood/ebony accidental sharps!
    #   * Front Face of the Walnut Case (y=17..21, x=2..45):
    #     - Paneled walnut front with drop-front keywell lip beneath the keys and gilded molding panels flanking it.

    # 1. Ground Contact Shadow under legs and stretcher
    hline(img, 3, 9, 30, shad[1])
    hline(img, 38, 44, 30, shad[1])
    hline(img, 4, 43, 29, shad[0])
    hline(img, 8, 39, 30, shad[2])

    # 2. Four Turned Walnut Legs & Lower Trestle Stretcher (y=21..30)
    # Rear Left Turned Leg (x=7..9, y=21..28 — slightly recessed in 3/4 depth)
    for y, w_col in ((22, dk_wal[3]), (23, dk_wal[2]), (24, dk_wal[4]), (25, dk_wal[2]), (26, dk_wal[3]), (27, dk_wal[2])):
        px(img, 7, y, dk_wal[0])
        px(img, 8, y, w_col)
        px(img, 9, y, dk_wal[1])
        px(img, 10, y, dk_wal[0])
    hline(img, 7, 10, 28, dk_wal[0])

    # Rear Right Turned Leg (x=37..40, y=21..28)
    for y, w_col in ((22, dk_wal[3]), (23, dk_wal[2]), (24, dk_wal[4]), (25, dk_wal[2]), (26, dk_wal[3]), (27, dk_wal[2])):
        px(img, 37, y, dk_wal[0])
        px(img, 38, y, w_col)
        px(img, 39, y, dk_wal[1])
        px(img, 40, y, dk_wal[0])
    hline(img, 37, 40, 28, dk_wal[0])

    # Horizontal Turned Stretcher Bar connecting left & right leg pairs (y=26..27, x=6..41)
    hline(img, 6, 41, 25, dk_wal[0])
    hline(img, 6, 41, 26, walnut[4])
    hline(img, 6, 41, 27, dk_wal[0])
    # Turned baluster swellings along the stretcher
    for bx in (13, 19, 24, 28, 34):
        px(img, bx, 25, walnut[3])
        px(img, bx, 26, walnut[5])
        px(img, bx, 27, dk_wal[2])

    # Left & Right side trestle runners connecting front leg to rear leg in 3/4 depth
    px(img, 6, 26, walnut[4])
    px(img, 7, 25, walnut[3])
    px(img, 40, 25, walnut[3])
    px(img, 41, 26, walnut[2])

    # Front Left Turned Leg (x=3..6, y=22..30 — distinct bulb-and-ring lathe turnings)
    leg_profile_l = [
        (22, 3, 6, walnut[4], walnut[2]),  # top block
        (23, 4, 5, walnut[3], dk_wal[2]),  # necking
        (24, 3, 6, walnut[6], walnut[3]),  # upper bulb turning
        (25, 3, 6, walnut[5], walnut[2]),  # bulb belly
        (26, 4, 5, walnut[3], dk_wal[2]),  # ring waist
        (27, 3, 6, walnut[5], walnut[3]),  # lower baluster
        (28, 4, 5, walnut[4], walnut[2]),  # taper
        (29, 3, 6, walnut[5], walnut[2]),  # bun foot
    ]
    for y, x1, x2, hi, lo in leg_profile_l:
        px(img, x1 - 1, y, dk_wal[0])
        px(img, x2 + 1, y, dk_wal[0])
        px(img, x1, y, hi)
        if x2 > x1:
            for mx in range(x1 + 1, x2):
                px(img, mx, y, walnut[4])
            px(img, x2, y, lo)
    hline(img, 3, 6, 30, dk_wal[0])

    # Front Right Turned Leg (x=41..44, y=22..30)
    for y, x1_l, x2_l, hi, lo in leg_profile_l:
        x1 = 47 - x2_l
        x2 = 47 - x1_l
        px(img, x1 - 1, y, dk_wal[0])
        px(img, x2 + 1, y, dk_wal[0])
        px(img, x1, y, walnut[4] if hi == walnut[6] else walnut[3])
        if x2 > x1:
            for mx in range(x1 + 1, x2):
                px(img, mx, y, walnut[3])
            px(img, x2, y, dk_wal[2])
    hline(img, 41, 44, 30, dk_wal[0])

    # 3. Broad Propped Lid rising above the soundboard (y=1..9, x=3..43)
    # Hinged along back rail (y=9, x=4..43), tilted open at ~45 deg toward top-front!
    # Slight 3/4 perspective slant: top front edge of lid runs from x=3..42 at y=1..2
    frect(img, 4, 2, 42, 9, inlay[4])
    # Dark walnut exterior lid rim / molding framing the warm inner lid panel
    hline(img, 3, 42, 1, dk_wal[0])
    hline(img, 4, 42, 2, walnut[5])   # top lip catching top-left light
    hline(img, 30, 42, 2, walnut[4])
    vline(img, 3, 2, 9, dk_wal[0])
    vline(img, 4, 2, 9, walnut[5])
    vline(img, 42, 2, 9, walnut[3])
    vline(img, 43, 2, 9, dk_wal[0])
    hline(img, 4, 43, 9, dk_wal[0])   # hinge shadow line meeting back of case

    # Warm cedar/walnut marquetry panel inside the broad open lid (y=3..8, x=5..41)
    orect(img, 5, 3, 41, 8, walnut[3])
    frect(img, 6, 4, 40, 7, inlay[5])
    # Rightward gentle light falloff across lid interior
    frect(img, 26, 4, 40, 7, inlay[4])
    frect(img, 35, 4, 40, 7, inlay[3])
    # Decorative gold/dark arabesque cartouche / Latin motto band inside court virginal lid!
    orect(img, 8, 4, 38, 7, gold[3])
    hline(img, 10, 16, 5, walnut[2])
    hline(img, 19, 28, 5, walnut[2])
    hline(img, 31, 36, 5, walnut[2])
    hline(img, 12, 22, 6, inlay[3])
    hline(img, 25, 34, 6, inlay[3])
    # Bright catchlight at top-left corner of lid
    hline(img, 4, 18, 2, walnut[6])

    # 4. Open Top Plane of Walnut Case & Gold Soundboard (y=10..17, x=2..45)
    # Outer walnut case rim in 3/4 perspective: back at x=4..43 (y=10), front at x=2..45 (y=17)
    # Fill top interior first with Gold Soundboard!
    frect(img, 4, 10, 43, 16, gold[3])
    # Top-left bright gold soundboard sheen, shading softly on right
    frect(img, 5, 10, 26, 13, gold[4])
    hline(img, 6, 20, 10, gold[5])
    frect(img, 35, 10, 43, 16, gold[2])

    # Soundboard details:
    # Ornate pierced Gilded Soundhole Rose on right-center of soundboard (x=32..36, y=11..13)
    frect(img, 33, 11, 35, 13, walnut[2])
    px(img, 34, 12, gold[5])
    px(img, 32, 12, gold[4])
    px(img, 36, 12, gold[2])
    px(img, 34, 11, gold[5])
    px(img, 34, 13, gold[2])

    # Curved dark walnut bridges on gold soundboard (left wrestplank/bridge & right bent-bridge)
    px(img, 7, 11, walnut[3])
    px(img, 8, 12, walnut[3])
    px(img, 39, 11, walnut[3])
    px(img, 38, 12, walnut[3])
    px(img, 37, 13, walnut[3])
    px(img, 36, 14, walnut[3])

    # Fine horizontal harp/virginal strings glinting across the gold soundboard (y=11, 12, 14)
    hline(img, 8, 38, 11, straw[3])
    hline(img, 10, 25, 11, gold[5])
    hline(img, 9, 37, 12, straw[2])
    hline(img, 35, 41, 14, straw[2])
    # Jack rail (slender walnut bar running front-to-back over the strings at x=28..29, y=10..13)
    vline(img, 28, 10, 13, walnut[5])
    vline(img, 29, 10, 13, walnut[2])

    # Walnut Case Side Walls in 3/4 Perspective (sloping outward from back y=10 to front y=17)
    # Left cheek wall
    px(img, 3, 10, dk_wal[0])
    px(img, 4, 10, walnut[5])
    for dy, y in enumerate(range(11, 18)):
        lx = 3 if dy < 3 else 2
        px(img, lx, y, dk_wal[0])
        px(img, lx + 1, y, walnut[6] if dy < 4 else walnut[5])
        px(img, lx + 2, y, walnut[3])

    # Right cheek wall
    px(img, 43, 10, walnut[3])
    px(img, 44, 10, dk_wal[0])
    for dy, y in enumerate(range(11, 18)):
        rx = 44 if dy < 3 else 45
        px(img, rx, y, dk_wal[0])
        px(img, rx - 1, y, walnut[3])
        px(img, rx - 2, y, walnut[4])

    # Diagonal Prop Stick holding the broad lid open on the right side!
    # Runs from right case rim (x=42, y=13) up-left to inner lid edge (x=39, y=4)
    stick_pts = [(42, 13), (42, 12), (41, 11), (41, 10), (41, 9), (40, 8), (40, 7), (40, 6), (39, 5), (39, 4)]
    for sx, sy in stick_pts:
        px(img, sx, sy, inlay[6])
        px(img, sx + 1, sy, dk_wal[1])

    # 5. Recessed Keyboard Across the Front (x=7..35, y=13..17)
    # Virginal keywell sits inset into the front of the case, flanked by walnut cheek blocks
    # Walnut keywell frame & crimson felt nameboard strip behind keys (y=13)
    vline(img, 6, 13, 17, dk_wal[0])
    vline(img, 36, 13, 17, dk_wal[0])
    hline(img, 7, 35, 12, walnut[2])   # inner walnut keywell back rail
    hline(img, 7, 35, 13, red[3])      # crimson velvet jack/keybed cloth strip!

    # Right-side lidded tuning-key box next to keyboard (classic virginal layout x=37..42, y=14..16)
    frect(img, 37, 14, 42, 16, walnut[4])
    hline(img, 37, 42, 14, gold[3])    # gilt border trim

    # Alternating Ivory Natural Keys and Black (Dark Ebony/Kuro) Sharp Keys across x=7..35, y=14..17!
    # 15 natural key columns (2px or 1px pitch -> crisp unmistakable 1px ivory / 1px key-gap or 2px keys with black accidentals at top!)
    # Let's make 15 crisp 2px-wide ivory natural keys? 15 * 2 = 30px (x=6..35)!
    # Wait: x=7..35 is 29 pixels: 15 ivory keys at even columns (7, 9, 11, ..., 35) separated by dark key seams & black sharps!
    # At 1x pixel art (48x32), alternating 1px bright ivory pillars (y=14..17) with black accidental keys at the back half (y=14..15)
    # and dark key-division shadow / ivory front tails (y=16..17) reads with razor-sharp piano/virginal clarity!
    ebony = PAL["kuro"]
    # Base ivory bed (y=14..17, x=7..35)
    frect(img, 7, 14, 35, 16, ivory[6])
    hline(img, 7, 35, 17, ivory[4])    # front vertical key-front thickness!

    # Carve key divisions & black accidental keys in authentic 2-3 octave grouping
    # Odd x (7, 9, 11, ..., 35) = centers of 15 bright ivory natural keys
    # Even x (8, 10, 12, ..., 34) = seams between naturals; where an accidental exists, a raised black key sits at y=14..15!
    # Octave pattern of sharps between naturals (C# D# _ F# G# A# _):
    sharp_offsets = {0, 1, 3, 4, 5}  # indices within a 7-note octave that have a black key
    for i, seam_x in enumerate(range(8, 35, 2)):
        # Front seam between ivory naturals (y=16..17)
        px(img, seam_x, 16, ivory[2])
        px(img, seam_x, 17, walnut[1])
        if (i % 7) in sharp_offsets:
            # Raised black accidental key (y=14..15) with tiny top highlight at y=14
            px(img, seam_x, 14, ebony[2])
            px(img, seam_x, 15, ebony[0])
        else:
            # Natural-only seam (E-F or B-C) runs all the way back as a subtle shadow line
            px(img, seam_x, 14, ivory[3])
            px(img, seam_x, 15, ivory[2])

    # Extra bright catchlight on top-left ivory keys
    for kx in range(7, 23, 2):
        px(img, kx, 15, ivory[6])
        px(img, kx, 16, ivory[6])

    # 6. Walnut Case Front Face & Gilded Molding (y=18..21, x=2..45)
    frect(img, 2, 18, 45, 21, walnut[3])
    vline(img, 2, 17, 21, dk_wal[0])
    vline(img, 45, 17, 21, dk_wal[0])
    hline(img, 2, 45, 21, dk_wal[0])

    # Top edge bevel of front case walls flanking keyboard (x=3..6 and x=36..44 at y=17)
    hline(img, 3, 6, 17, walnut[6])
    hline(img, 36, 44, 17, walnut[5])
    # Recessed keywell sill rail directly under the ivory keys (x=6..36, y=18)
    hline(img, 6, 36, 18, walnut[5])

    # Decorative Gilt Court Panels along the walnut front face (y=19..20)
    # Left cheek panel
    frect(img, 4, 19, 5, 20, walnut[4])
    px(img, 4, 19, gold[3])
    # Under-keyboard molded walnut & gilt panels
    orect(img, 8, 19, 20, 20, gold[2])
    hline(img, 9, 19, 19, walnut[4])
    px(img, 21, 19, gold[4])  # small brass keyhole escutcheon
    orect(img, 23, 19, 34, 20, gold[2])
    hline(img, 24, 33, 19, walnut[3])
    # Right front gilded panel
    orect(img, 37, 18, 43, 20, gold[2])
    frect(img, 38, 19, 42, 19, walnut[2])
    px(img, 40, 19, gold[3])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-folio-press": (draw_folio_press(), (32, 32)),
        "fa-sedan-chair": (draw_sedan_chair(), (48, 32)),
        "fa-court-virginal": (draw_court_virginal(), (48, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()