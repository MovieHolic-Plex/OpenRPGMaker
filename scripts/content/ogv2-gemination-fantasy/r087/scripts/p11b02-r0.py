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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {rgba[:3] for cols in RAMPS.values() for rgba in cols}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def set_px(px, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 48:
        px[x, y] = rgba


def hspan(px, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        set_px(px, x, y, rgba)


def vspan(px, x: int, y0: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        set_px(px, x, y, rgba)


def fill_rect(px, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(px, x, y, rgba)


def draw_catercorner_folio_shelf() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    px = img.load()

    # 1. Opaque soft contact shadow beneath the broad catercorner foot
    for x in range(2, 6):
        y_b = x + 38
        set_px(px, x, y_b + 1, col("asphalt", 0))
        if x >= 3:
            set_px(px, x, y_b + 2, col("asphalt", 1))
    hspan(px, 12, 19, 44, col("asphalt", 0))
    set_px(px, 5, 45, col("asphalt", 1))
    hspan(px, 6, 26, 45, col("asphalt", 0))
    set_px(px, 27, 45, col("asphalt", 1))
    hspan(px, 8, 25, 46, col("asphalt", 1))
    for x in range(27, 31):
        y_b = 69 - x
        set_px(px, x, y_b + 1, col("asphalt", 0))
        set_px(px, x, y_b + 2, col("asphalt", 1))

    # 2. Main cabinet walls (catercorner: angled left & right side walls + front face)
    # Left 45-degree angled side wall (lit from top-left)
    vspan(px, 2, 12, 35, col("wood", 0))
    for x in range(3, 6):
        y_start = x + 10
        y_end = x + 34
        vspan(px, x, y_start, y_end, col("wood", 4))
        set_px(px, x, y_start, col("wood", 1))
    vspan(px, 3, 14, 19, col("wood", 5))
    set_px(px, 3, 23, col("wood", 3))
    set_px(px, 3, 31, col("wood", 3))
    set_px(px, 5, 26, col("wood", 3))
    # Recessed side panel on left angled wall
    set_px(px, 4, 17, col("wood", 2))
    vspan(px, 4, 18, 33, col("wood", 3))
    set_px(px, 4, 34, col("wood", 5))

    # Right 45-degree angled side wall (shaded away from top-left light)
    vspan(px, 29, 12, 35, col("wood", 0))
    for x in range(26, 29):
        y_start = 41 - x
        y_end = 65 - x
        vspan(px, x, y_start, y_end, col("wood", 1))
        set_px(px, x, y_start, col("darkwood", 1))
    vspan(px, 26, 18, 27, col("wood", 2))
    # Recessed side panel on right angled wall
    set_px(px, 27, 17, col("darkwood", 1))
    vspan(px, 27, 18, 33, col("darkwood", 2))
    set_px(px, 27, 34, col("wood", 2))

    # Vertical chamfer corner ridges framing the front face
    vspan(px, 6, 16, 39, col("wood", 5))
    set_px(px, 6, 17, col("wood", 3))
    vspan(px, 6, 31, 39, col("wood", 4))

    vspan(px, 25, 16, 39, col("wood", 2))
    set_px(px, 25, 17, col("wood", 1))

    # Center front face (x = 7..24, y = 17..39)
    fill_rect(px, 7, 17, 10, 39, col("wood", 4))
    fill_rect(px, 11, 17, 20, 39, col("wood", 3))
    fill_rect(px, 21, 17, 24, 39, col("wood", 2))

    # Under-cornice shadow and upper walnut frieze
    set_px(px, 7, 17, col("wood", 2))
    hspan(px, 8, 24, 17, col("wood", 1))
    hspan(px, 7, 12, 18, col("wood", 4))
    hspan(px, 13, 20, 18, col("wood", 3))
    hspan(px, 21, 24, 18, col("wood", 2))
    hspan(px, 9, 10, 18, col("wood", 5))
    set_px(px, 16, 18, col("wood", 2))

    # Subtle walnut wood grain on side pillars
    set_px(px, 7, 23, col("wood", 3))
    set_px(px, 7, 31, col("wood", 3))
    set_px(px, 24, 25, col("wood", 1))
    set_px(px, 24, 33, col("wood", 1))

    # Molded frame around the ONE square compartment (14x14 cavity at x=9..22, y=20..33)
    set_px(px, 8, 19, col("wood", 2))
    hspan(px, 9, 23, 19, col("wood", 1))
    vspan(px, 8, 20, 33, col("wood", 2))
    vspan(px, 23, 20, 28, col("wood", 4))
    vspan(px, 23, 29, 33, col("wood", 3))

    # Proud horizontal shelf sill beneath the compartment
    hspan(px, 8, 10, 34, col("wood", 6))
    hspan(px, 11, 17, 34, col("wood", 5))
    hspan(px, 18, 23, 34, col("wood", 4))
    hspan(px, 8, 10, 35, col("wood", 4))
    hspan(px, 11, 18, 35, col("wood", 3))
    hspan(px, 19, 23, 35, col("wood", 2))

    # Solid lower walnut wainscot apron (y = 36..39)
    hspan(px, 8, 23, 36, col("wood", 1))
    hspan(px, 9, 22, 37, col("wood", 2))
    hspan(px, 9, 16, 38, col("wood", 3))
    hspan(px, 17, 22, 38, col("wood", 2))
    hspan(px, 9, 15, 39, col("wood", 4))
    hspan(px, 16, 22, 39, col("wood", 3))

    # 3. Recessed 14x14 square compartment interior (x = 9..22, y = 20..33)
    fill_rect(px, 9, 20, 22, 33, col("darkwood", 2))
    hspan(px, 9, 16, 20, col("darkwood", 0))
    hspan(px, 17, 22, 20, col("darkwood", 1))
    vspan(px, 9, 20, 26, col("darkwood", 0))
    vspan(px, 9, 27, 33, col("darkwood", 1))
    vspan(px, 10, 21, 33, col("darkwood", 1))
    vspan(px, 16, 21, 24, col("darkwood", 1))
    vspan(px, 21, 21, 33, col("darkwood", 3))
    vspan(px, 22, 22, 33, col("wood", 2))
    set_px(px, 21, 21, col("darkwood", 1))
    set_px(px, 22, 21, col("darkwood", 1))

    # 4. Horizontal stack of flat large folio books inside compartment
    # Folio 1 (bottom, widest heavy burgundy folio: x = 9..22, y = 32..33)
    hspan(px, 9, 10, 32, col("maple", 4))
    set_px(px, 11, 32, col("yellow", 2))
    hspan(px, 12, 13, 32, col("maple", 3))
    set_px(px, 14, 32, col("yellow", 3))
    set_px(px, 15, 32, col("yellow", 2))
    hspan(px, 16, 17, 32, col("maple", 2))
    set_px(px, 18, 32, col("yellow", 2))
    hspan(px, 19, 21, 32, col("maple", 2))
    set_px(px, 22, 32, col("yellow", 2))
    hspan(px, 9, 14, 33, col("maple", 1))
    hspan(px, 15, 22, 33, col("maple", 0))

    # Folio 2 (lower-middle crimson folio, shifted 1px left: x = 9..21, y = 30..31)
    set_px(px, 9, 30, col("yellow", 3))
    hspan(px, 10, 12, 30, col("red", 4))
    set_px(px, 13, 30, col("yellow", 3))
    hspan(px, 14, 17, 30, col("red", 3))
    set_px(px, 18, 30, col("yellow", 2))
    hspan(px, 19, 21, 30, col("red", 2))
    hspan(px, 9, 11, 31, col("red", 2))
    hspan(px, 12, 19, 31, col("red", 1))
    set_px(px, 20, 31, col("cream", 2))
    set_px(px, 21, 31, col("red", 0))

    # Folio 3 (upper-middle russet-red folio, shifted 1px right: x = 10..22, y = 28..29)
    set_px(px, 10, 28, col("aka", 5))
    set_px(px, 11, 28, col("aka", 4))
    set_px(px, 12, 28, col("yellow", 3))
    hspan(px, 13, 16, 28, col("aka", 4))
    set_px(px, 17, 28, col("yellow", 2))
    hspan(px, 18, 20, 28, col("aka", 3))
    set_px(px, 21, 28, col("aka", 4))
    set_px(px, 22, 28, col("aka", 2))
    hspan(px, 10, 14, 29, col("aka", 2))
    hspan(px, 15, 20, 29, col("aka", 1))
    set_px(px, 21, 29, col("cream", 2))
    set_px(px, 22, 29, col("aka", 1))

    # Folio 4 (top royal-blue folio lying flat, showing 3/4 cover + spine + pages: x = 10..21, y = 23..27)
    # Receding top cover plane (y = 23..25)
    set_px(px, 11, 23, col("blue", 1))
    hspan(px, 12, 18, 23, col("blue", 2))
    hspan(px, 19, 20, 23, col("blue", 1))

    hspan(px, 10, 13, 24, col("blue", 3))
    set_px(px, 14, 24, col("yellow", 4))
    hspan(px, 15, 16, 24, col("yellow", 3))
    hspan(px, 17, 19, 24, col("blue", 3))
    hspan(px, 20, 21, 24, col("blue", 2))

    set_px(px, 10, 25, col("blue", 4))
    set_px(px, 11, 25, col("blue", 5))
    hspan(px, 12, 16, 25, col("blue", 4))
    hspan(px, 17, 19, 25, col("blue", 3))
    set_px(px, 20, 25, col("yellow", 3))
    set_px(px, 21, 25, col("blue", 2))

    # Curved left blue spine wrapping horizontal cream page block (y = 26)
    set_px(px, 10, 26, col("blue", 3))
    set_px(px, 11, 26, col("blue", 2))
    hspan(px, 12, 15, 26, col("cream", 4))
    hspan(px, 16, 18, 26, col("cream", 3))
    hspan(px, 19, 20, 26, col("cream", 2))
    set_px(px, 21, 26, col("blue", 1))

    # Lower blue cover board resting flat on the red folios (y = 27)
    hspan(px, 10, 11, 27, col("blue", 1))
    hspan(px, 12, 18, 27, col("blue", 2))
    hspan(px, 19, 20, 27, col("blue", 1))
    set_px(px, 21, 27, col("blue", 0))

    # 5. Broad wooden pedestal foot wrapping the catercorner footprint (y = 36..44)
    # Left angled foot wing (x = 1..5)
    vspan(px, 1, 36, 39, col("wood", 0))
    for x in range(2, 5):
        y_t = x + 34
        y_b = x + 38
        set_px(px, x, y_t, col("wood", 6) if x == 4 else col("wood", 5))
        set_px(px, x, y_t + 1, col("wood", 4))
        set_px(px, x, y_t + 2, col("wood", 4))
        set_px(px, x, y_t + 3, col("wood", 3))
        set_px(px, x, y_b, col("wood", 0))

    set_px(px, 5, 39, col("wood", 6))
    set_px(px, 5, 40, col("wood", 5))
    set_px(px, 5, 41, col("wood", 4))
    set_px(px, 5, 42, col("wood", 3))
    vspan(px, 5, 43, 44, col("wood", 0))

    # Front broad foot plinth and corner bracket feet (x = 6..25, y = 40..44)
    hspan(px, 6, 8, 40, col("wood", 6))
    hspan(px, 9, 16, 40, col("wood", 5))
    hspan(px, 17, 25, 40, col("wood", 4))

    hspan(px, 6, 15, 41, col("wood", 4))
    hspan(px, 16, 25, 41, col("wood", 3))

    hspan(px, 6, 14, 42, col("wood", 3))
    hspan(px, 15, 25, 42, col("wood", 2))

    hspan(px, 6, 8, 43, col("wood", 3))
    hspan(px, 9, 10, 43, col("wood", 2))
    hspan(px, 11, 20, 43, col("wood", 0))
    hspan(px, 21, 23, 43, col("wood", 2))
    hspan(px, 24, 25, 43, col("wood", 1))

    hspan(px, 6, 11, 44, col("wood", 0))
    hspan(px, 20, 25, 44, col("wood", 0))

    # Right angled foot wing (x = 26..30)
    set_px(px, 26, 39, col("wood", 3))
    set_px(px, 26, 40, col("wood", 2))
    set_px(px, 26, 41, col("wood", 2))
    set_px(px, 26, 42, col("wood", 1))
    vspan(px, 26, 43, 44, col("wood", 0))

    for x in range(27, 30):
        y_t = 65 - x
        y_b = 69 - x
        set_px(px, x, y_t, col("wood", 2))
        set_px(px, x, y_t + 1, col("wood", 1))
        set_px(px, x, y_t + 2, col("wood", 1))
        set_px(px, x, y_t + 3, col("darkwood", 2))
        set_px(px, x, y_b, col("wood", 0))
    vspan(px, 30, 36, 39, col("wood", 0))

    # 6. Diamond-turned 3/4 top plane & overhanging cornice (y = 2..16, ~33% of height)
    # Back diamond half of top surface (y = 2..9)
    hspan(px, 15, 16, 2, col("wood", 0))
    for y in range(3, 10):
        half = (y - 2) * 2
        x_left = 15 - half
        x_right = 16 + half
        for x in range(x_left, x_right + 1):
            if x <= x_left + 1 or x >= x_right - 1:
                set_px(px, x, y, col("wood", 0))
            elif x <= x_left + 3:
                set_px(px, x, y, col("wood", 5))
            elif x >= x_right - 3:
                set_px(px, x, y, col("wood", 3))
            elif x < 16:
                set_px(px, x, y, col("wood", 4))
            else:
                set_px(px, x, y, col("wood", 3))

    # Front chamfered return half of top surface (y = 10..14)
    for y in range(10, 15):
        inset = y - 9
        x_left = 1 + inset
        x_right = 30 - inset
        for x in range(x_left, x_right + 1):
            if y == 14:
                if x <= 10:
                    set_px(px, x, y, col("wood", 6))
                elif x <= 18:
                    set_px(px, x, y, col("wood", 5))
                else:
                    set_px(px, x, y, col("wood", 4))
            elif x <= x_left + 1:
                set_px(px, x, y, col("wood", 6) if y >= 11 else col("wood", 5))
            elif x >= x_right - 1:
                set_px(px, x, y, col("wood", 3))
            elif x < 16:
                set_px(px, x, y, col("wood", 4))
            else:
                set_px(px, x, y, col("wood", 3))

    # Recessed diamond/pentagon wood inlay panel on the top plane (y = 5..12)
    inlay_spans = {
        5: (13, 18),
        6: (11, 20),
        7: (9, 22),
        8: (7, 24),
        9: (5, 26),
        10: (6, 25),
        11: (7, 24),
        12: (8, 23),
    }
    for y, (xl, xr) in inlay_spans.items():
        for x in range(xl, xr + 1):
            if y <= 9 and x <= xl + 1:
                set_px(px, x, y, col("wood", 2))
            elif y <= 9 and x >= xr - 1:
                set_px(px, x, y, col("wood", 2))
            elif y == 12:
                set_px(px, x, y, col("wood", 5) if x <= 16 else col("wood", 4))
            elif y >= 10 and x == xl:
                set_px(px, x, y, col("wood", 3))
            elif y >= 10 and x == xr:
                set_px(px, x, y, col("wood", 4))
            else:
                set_px(px, x, y, col("wood", 4) if x <= 14 else col("wood", 3))

    # Subtle walnut grain lines inside the top inlay panel
    hspan(px, 10, 14, 8, col("wood", 3))
    hspan(px, 16, 21, 9, col("wood", 2))
    hspan(px, 9, 13, 10, col("wood", 5))
    hspan(px, 17, 21, 11, col("wood", 4))

    # Overhanging cornice vertical rim along left chamfer, front face, and right chamfer
    vspan(px, 1, 9, 11, col("wood", 0))
    set_px(px, 2, 11, col("wood", 4))
    for x in range(3, 6):
        y_rim = x + 9
        set_px(px, x, y_rim, col("wood", 5))

    set_px(px, 6, 15, col("wood", 5))
    hspan(px, 7, 15, 15, col("wood", 4))
    hspan(px, 16, 24, 15, col("wood", 3))
    set_px(px, 25, 15, col("wood", 2))

    set_px(px, 6, 16, col("wood", 2))
    hspan(px, 7, 24, 16, col("wood", 1))
    set_px(px, 25, 16, col("wood", 0))

    for x in range(26, 29):
        y_rim = 40 - x
        set_px(px, x, y_rim, col("wood", 2))
    set_px(px, 29, 11, col("wood", 1))
    vspan(px, 30, 9, 11, col("wood", 0))

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-library-catercorner-folio-shelf"
    img = draw_catercorner_folio_shelf()
    validate_sprite(img, (32, 48))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()