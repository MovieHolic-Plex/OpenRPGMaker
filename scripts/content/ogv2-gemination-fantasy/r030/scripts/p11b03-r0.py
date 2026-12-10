import os
import pathlib
import random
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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def put(px, w: int, h: int, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Out of bounds pixel ({x}, {y}) for size {w}x{h}")
    px[x, y] = (rgb[0], rgb[1], rgb[2], 255)


def clear_px(px, w: int, h: int, x: int, y: int) -> None:
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Out of bounds pixel ({x}, {y}) for size {w}x{h}")
    px[x, y] = (0, 0, 0, 0)


def hspan(px, w: int, h: int, x0: int, x1: int, y: int, rgb: tuple[int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, rgb)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_dungeon_puzzle_jigsaw() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    st = PAL["stone"]     # Tile 1 (left): pale warm limestone, interlocked with Tile 2
    kw = PAL["kawara"]    # Tile 2 (middle): slate blue-grey, fitted left & open socket right
    ch = PAL["cha"]       # Tile 3 (right): warm ochre sandstone, apart with protruding round tab

    # Ground contact shadows (opaque dark pixels under beveled slabs)
    put(px, w, h, 1, 13, ink[0])
    put(px, w, h, 19, 13, ink[0])
    hspan(px, w, h, 2, 18, 14, ink[0])

    put(px, w, h, 21, 10, ink[0])
    hspan(px, w, h, 22, 23, 11, ink[0])
    put(px, w, h, 24, 13, ink[0])
    put(px, w, h, 30, 13, ink[0])
    hspan(px, w, h, 25, 29, 14, ink[0])

    # --- TILE 1 (left, x=1..10) & TILE 2 (middle, x=7..19) ---
    # Top outlines (y=1)
    hspan(px, w, h, 2, 7, 1, st[0])
    hspan(px, w, h, 8, 18, 1, kw[0])

    # Top faces (y=2..7)
    # y=2: bevel top highlights + seam above interlocked tab
    put(px, w, h, 1, 2, st[0])
    hspan(px, w, h, 2, 6, 2, st[6])
    put(px, w, h, 7, 2, st[0])
    put(px, w, h, 8, 2, kw[6])
    hspan(px, w, h, 9, 10, 2, kw[0])
    hspan(px, w, h, 11, 17, 2, kw[6])
    put(px, w, h, 18, 2, kw[5])
    put(px, w, h, 19, 2, kw[0])

    # y=3: tab head upper swell + Tile 2 right socket upper jaw & inner 3D wall
    put(px, w, h, 1, 3, st[0])
    put(px, w, h, 2, 3, st[6])
    hspan(px, w, h, 3, 6, 3, st[5])
    put(px, w, h, 7, 3, st[0])
    put(px, w, h, 8, 3, kw[0])
    put(px, w, h, 9, 3, st[6])
    put(px, w, h, 10, 3, st[5])
    put(px, w, h, 11, 3, kw[0])
    hspan(px, w, h, 12, 15, 3, kw[5])
    put(px, w, h, 16, 3, kw[0])
    put(px, w, h, 17, 3, kw[3])
    put(px, w, h, 18, 3, kw[2])
    put(px, w, h, 19, 3, kw[0])

    # y=4: tab neck continuous into tab head + Tile 2 socket opening on right
    put(px, w, h, 1, 4, st[0])
    put(px, w, h, 2, 4, st[6])
    hspan(px, w, h, 3, 10, 4, st[5])
    put(px, w, h, 11, 4, kw[0])
    hspan(px, w, h, 12, 15, 4, kw[5])
    put(px, w, h, 16, 4, kw[0])
    hspan(px, w, h, 17, 18, 4, kw[0])
    # (19, 4) remains transparent open mouth of socket

    # y=5: tab neck lower row + fully open jigsaw socket mouth at (17..19, 5)
    put(px, w, h, 1, 5, st[0])
    put(px, w, h, 2, 5, st[5])
    hspan(px, w, h, 3, 8, 5, st[4])
    put(px, w, h, 9, 5, st[5])
    put(px, w, h, 10, 5, st[4])
    put(px, w, h, 11, 5, kw[0])
    hspan(px, w, h, 12, 15, 5, kw[5])
    put(px, w, h, 16, 5, kw[0])
    # (17, 5), (18, 5), (19, 5) remain transparent open socket

    # y=6: tab head lower swell + Tile 2 right socket lower jaw hook
    put(px, w, h, 1, 6, st[0])
    put(px, w, h, 2, 6, st[5])
    hspan(px, w, h, 3, 6, 6, st[4])
    put(px, w, h, 7, 6, st[0])
    put(px, w, h, 8, 6, kw[0])
    hspan(px, w, h, 9, 10, 6, st[4])
    put(px, w, h, 11, 6, kw[0])
    hspan(px, w, h, 12, 15, 6, kw[4])
    hspan(px, w, h, 16, 19, 6, kw[0])

    # y=7: lower top-face margin + dark seam below tab head
    put(px, w, h, 1, 7, st[0])
    put(px, w, h, 2, 7, st[5])
    hspan(px, w, h, 3, 6, 7, st[4])
    put(px, w, h, 7, 7, st[0])
    put(px, w, h, 8, 7, kw[4])
    hspan(px, w, h, 9, 10, 7, kw[0])
    hspan(px, w, h, 11, 16, 7, kw[4])
    hspan(px, w, h, 17, 18, 7, kw[5])
    put(px, w, h, 19, 7, kw[0])

    # Carved Rune 1 on Tile 1 (Trident / Algiz rune at x=3..5, y=3..6)
    for rx, ry in [(3, 3), (5, 3), (3, 4), (4, 4), (5, 4), (4, 5), (4, 6)]:
        put(px, w, h, rx, ry, st[1])
    for hx, hy in [(3, 5), (5, 5), (5, 6)]:
        put(px, w, h, hx, hy, st[6])

    # Carved Rune 2 on Tile 2 (Diamond / Ingwaz rune at x=13..15, y=3..6)
    for rx, ry in [(14, 3), (13, 4), (15, 4), (13, 5), (15, 5), (14, 6)]:
        put(px, w, h, rx, ry, kw[1])
    put(px, w, h, 14, 4, kw[7])
    put(px, w, h, 15, 6, kw[7])

    # Beveled front ridges (y=8)
    put(px, w, h, 1, 8, st[0])
    hspan(px, w, h, 2, 5, 8, st[6])
    put(px, w, h, 6, 8, st[5])
    put(px, w, h, 7, 8, st[0])
    hspan(px, w, h, 8, 16, 8, kw[7])
    hspan(px, w, h, 17, 18, 8, kw[6])
    put(px, w, h, 19, 8, kw[0])

    # Thick stone front faces (y=9..12) + vertical joint seam at x=7
    put(px, w, h, 1, 9, st[0])
    put(px, w, h, 2, 9, st[4])
    hspan(px, w, h, 3, 6, 9, st[3])
    put(px, w, h, 7, 9, st[0])
    put(px, w, h, 8, 9, kw[5])
    hspan(px, w, h, 9, 16, 9, kw[4])
    hspan(px, w, h, 17, 18, 9, kw[3])
    put(px, w, h, 19, 9, kw[0])

    put(px, w, h, 1, 10, st[0])
    put(px, w, h, 2, 10, st[3])
    put(px, w, h, 3, 10, st[2])
    put(px, w, h, 4, 10, st[1])
    put(px, w, h, 5, 10, st[4])
    put(px, w, h, 6, 10, st[2])
    put(px, w, h, 7, 10, st[0])
    put(px, w, h, 8, 10, kw[4])
    hspan(px, w, h, 9, 12, 10, kw[3])
    put(px, w, h, 13, 10, kw[1])
    put(px, w, h, 14, 10, kw[5])
    hspan(px, w, h, 15, 16, 10, kw[3])
    hspan(px, w, h, 17, 18, 10, kw[2])
    put(px, w, h, 19, 10, kw[0])

    put(px, w, h, 1, 11, st[0])
    put(px, w, h, 2, 11, st[3])
    put(px, w, h, 3, 11, st[2])
    put(px, w, h, 4, 11, st[1])
    hspan(px, w, h, 5, 6, 11, st[2])
    put(px, w, h, 7, 11, st[0])
    put(px, w, h, 8, 11, kw[3])
    hspan(px, w, h, 9, 12, 11, kw[2])
    put(px, w, h, 13, 11, kw[1])
    hspan(px, w, h, 14, 16, 11, kw[2])
    hspan(px, w, h, 17, 18, 11, kw[1])
    put(px, w, h, 19, 11, kw[0])

    put(px, w, h, 1, 12, st[0])
    hspan(px, w, h, 2, 6, 12, st[1])
    put(px, w, h, 7, 12, st[0])
    hspan(px, w, h, 8, 15, 12, kw[2])
    hspan(px, w, h, 16, 18, 12, kw[1])
    put(px, w, h, 19, 12, kw[0])

    # Bottom outlines (y=13)
    hspan(px, w, h, 2, 7, 13, st[0])
    hspan(px, w, h, 8, 18, 13, kw[0])

    # --- TILE 3 (right, x=21..30; column x=20 is full transparent gap) ---
    hspan(px, w, h, 25, 29, 1, ch[0])

    # y=2
    hspan(px, w, h, 22, 24, 2, ch[0])
    hspan(px, w, h, 25, 28, 2, ch[7])
    put(px, w, h, 29, 2, ch[6])
    put(px, w, h, 30, 2, ch[0])

    # y=3 (protruding round ochre tab top + neck undercut at x=24)
    put(px, w, h, 21, 3, ch[0])
    put(px, w, h, 22, 3, ch[7])
    put(px, w, h, 23, 3, ch[6])
    put(px, w, h, 24, 3, ch[0])
    hspan(px, w, h, 25, 29, 3, ch[6])
    put(px, w, h, 30, 3, ch[0])

    # y=4 (continuous neck joining tab head into ochre tile body)
    put(px, w, h, 21, 4, ch[0])
    hspan(px, w, h, 22, 29, 4, ch[6])
    put(px, w, h, 30, 4, ch[0])

    # y=5 (continuous neck lower row)
    put(px, w, h, 21, 5, ch[0])
    put(px, w, h, 22, 5, ch[6])
    hspan(px, w, h, 23, 24, 5, ch[5])
    put(px, w, h, 25, 5, ch[6])
    hspan(px, w, h, 26, 29, 5, ch[5])
    put(px, w, h, 30, 5, ch[0])

    # y=6 (tab head bottom + neck undercut at x=24)
    put(px, w, h, 21, 6, ch[0])
    hspan(px, w, h, 22, 23, 6, ch[5])
    put(px, w, h, 24, 6, ch[0])
    put(px, w, h, 25, 6, ch[6])
    hspan(px, w, h, 26, 29, 6, ch[5])
    put(px, w, h, 30, 6, ch[0])

    # y=7 (protruding tab's front bevel lip + main body lower top face)
    put(px, w, h, 21, 7, ch[0])
    hspan(px, w, h, 22, 23, 7, ch[7])
    put(px, w, h, 24, 7, ch[0])
    hspan(px, w, h, 25, 29, 7, ch[5])
    put(px, w, h, 30, 7, ch[0])

    # Carved Rune 3 on Tile 3 (Arrow / Tiwaz rune at x=26..28, y=3..6)
    for rx, ry in [(27, 3), (26, 4), (27, 4), (28, 4), (27, 5), (27, 6)]:
        put(px, w, h, rx, ry, ch[1])
    put(px, w, h, 28, 5, ch[7])
    put(px, w, h, 28, 6, ch[7])
    put(px, w, h, 27, 7, ch[7])

    # y=8 (tab 3D front face + main body front bevel ridge)
    put(px, w, h, 21, 8, ch[0])
    put(px, w, h, 22, 8, ch[4])
    put(px, w, h, 23, 8, ch[3])
    put(px, w, h, 24, 8, ch[0])
    hspan(px, w, h, 25, 28, 8, ch[7])
    put(px, w, h, 29, 8, ch[6])
    put(px, w, h, 30, 8, ch[0])

    # y=9..12 (tab front base + main body thick beveled front wall)
    put(px, w, h, 21, 9, ch[0])
    hspan(px, w, h, 22, 23, 9, ch[2])
    put(px, w, h, 24, 9, ch[0])
    put(px, w, h, 25, 9, ch[5])
    hspan(px, w, h, 26, 28, 9, ch[4])
    put(px, w, h, 29, 9, ch[3])
    put(px, w, h, 30, 9, ch[0])

    hspan(px, w, h, 22, 24, 10, ch[0])
    put(px, w, h, 25, 10, ch[4])
    hspan(px, w, h, 26, 28, 10, ch[3])
    put(px, w, h, 29, 10, ch[2])
    put(px, w, h, 30, 10, ch[0])

    put(px, w, h, 24, 11, ch[0])
    put(px, w, h, 25, 11, ch[3])
    put(px, w, h, 26, 11, ch[2])
    put(px, w, h, 27, 11, ch[1])
    put(px, w, h, 28, 11, ch[4])
    put(px, w, h, 29, 11, ch[2])
    put(px, w, h, 30, 11, ch[0])

    put(px, w, h, 24, 12, ch[0])
    hspan(px, w, h, 25, 26, 12, ch[2])
    hspan(px, w, h, 27, 29, 12, ch[1])
    put(px, w, h, 30, 12, ch[0])

    hspan(px, w, h, 25, 29, 13, ch[0])

    return img


def draw_knights_helmet_cache() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    st = PAL["steel"]
    cw = PAL["coolwhite"]
    rd = PAL["red"]
    sw = PAL["straw"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]

    # 1. Ground contact shadow under basket
    hspan(px, w, h, 5, 6, 29, ink[0])
    hspan(px, w, h, 25, 26, 29, ink[0])
    hspan(px, w, h, 6, 25, 30, ink[0])

    # 2. Basket back rim & deep dark interior hollow
    hspan(px, w, h, 8, 23, 13, wd[0])
    hspan(px, w, h, 5, 7, 14, wd[0])
    hspan(px, w, h, 8, 23, 14, cd[2])
    hspan(px, w, h, 24, 26, 14, wd[0])
    hspan(px, w, h, 3, 4, 15, wd[0])
    hspan(px, w, h, 5, 7, 15, cd[2])
    hspan(px, w, h, 8, 23, 15, dw[0])
    hspan(px, w, h, 24, 26, 15, cd[1])
    hspan(px, w, h, 27, 28, 15, wd[0])
    for y in range(16, 20):
        put(px, w, h, 3, y, wd[0])
        hspan(px, w, h, 4, 27, y, dw[0])
        put(px, w, h, 28, y, wd[0])

    # 3. HELMET 2 (Right shiny steel knight helmet with steel crest comb & beaked visor)
    # Crest comb (y=5..6)
    hspan(px, w, h, 20, 23, 5, st[0])
    hspan(px, w, h, 18, 19, 6, st[0])
    put(px, w, h, 20, 6, cw[5])
    put(px, w, h, 21, 6, st[6])
    hspan(px, w, h, 22, 23, 6, st[4])
    hspan(px, w, h, 24, 25, 6, st[0])

    # Dome (y=7..10)
    put(px, w, h, 17, 7, st[0])
    hspan(px, w, h, 18, 20, 7, st[6])
    put(px, w, h, 21, 7, cw[5])
    hspan(px, w, h, 22, 23, 7, st[5])
    hspan(px, w, h, 24, 25, 7, st[3])
    put(px, w, h, 26, 7, st[0])

    put(px, w, h, 16, 8, st[0])
    hspan(px, w, h, 17, 19, 8, st[5])
    put(px, w, h, 20, 8, cw[5])
    put(px, w, h, 21, 8, st[6])
    hspan(px, w, h, 22, 24, 8, st[4])
    hspan(px, w, h, 25, 26, 8, st[2])
    put(px, w, h, 27, 8, st[0])

    put(px, w, h, 16, 9, st[0])
    hspan(px, w, h, 17, 18, 9, st[4])
    hspan(px, w, h, 19, 21, 9, st[6])
    hspan(px, w, h, 22, 24, 9, st[4])
    hspan(px, w, h, 25, 26, 9, st[2])
    put(px, w, h, 27, 9, st[0])

    put(px, w, h, 16, 10, st[0])
    hspan(px, w, h, 17, 18, 10, st[3])
    hspan(px, w, h, 19, 23, 10, st[5])
    put(px, w, h, 24, 10, st[6])
    hspan(px, w, h, 25, 27, 10, st[3])
    put(px, w, h, 28, 10, st[0])

    # Visor upper plate (y=11)
    put(px, w, h, 16, 11, st[0])
    put(px, w, h, 17, 11, st[2])
    put(px, w, h, 18, 11, st[1])
    hspan(px, w, h, 19, 23, 11, st[4])
    put(px, w, h, 24, 11, st[6])
    hspan(px, w, h, 25, 27, 11, st[3])
    put(px, w, h, 28, 11, st[0])

    # Visor eye slits + gleaming vertical bridge (y=12)
    put(px, w, h, 16, 12, st[0])
    put(px, w, h, 17, 12, st[2])
    put(px, w, h, 18, 12, st[5])  # Hinge rivet
    put(px, w, h, 19, 12, st[3])
    hspan(px, w, h, 20, 23, 12, ink[0])  # Left visor slit
    put(px, w, h, 24, 12, cw[5])         # Vertical steel prow bar
    put(px, w, h, 25, 12, st[4])
    hspan(px, w, h, 26, 27, 12, ink[0])  # Right visor slit
    put(px, w, h, 28, 12, st[2])
    put(px, w, h, 29, 12, st[0])

    # Lower slit catch-light rim & beak prow (y=13)
    put(px, w, h, 16, 13, st[0])
    put(px, w, h, 17, 13, st[2])
    put(px, w, h, 18, 13, st[1])
    put(px, w, h, 19, 13, st[4])
    hspan(px, w, h, 20, 23, 13, st[6])
    put(px, w, h, 24, 13, cw[5])
    put(px, w, h, 25, 13, st[4])
    hspan(px, w, h, 26, 27, 13, st[4])
    put(px, w, h, 28, 13, st[2])
    put(px, w, h, 29, 13, st[0])

    # Angular lower visor guard with breathing holes (y=14..16)
    put(px, w, h, 16, 14, st[0])
    put(px, w, h, 17, 14, st[2])
    put(px, w, h, 18, 14, st[3])
    put(px, w, h, 19, 14, st[1])
    put(px, w, h, 20, 14, st[5])
    put(px, w, h, 21, 14, st[0])  # Vent hole
    put(px, w, h, 22, 14, st[5])
    put(px, w, h, 23, 14, st[0])  # Vent hole
    put(px, w, h, 24, 14, st[6])
    put(px, w, h, 25, 14, st[3])
    put(px, w, h, 26, 14, st[0])  # Vent hole
    put(px, w, h, 27, 14, st[2])
    put(px, w, h, 28, 14, st[0])

    put(px, w, h, 16, 15, st[0])
    hspan(px, w, h, 17, 18, 15, st[2])
    put(px, w, h, 19, 15, st[4])
    put(px, w, h, 20, 15, st[1])
    put(px, w, h, 21, 15, st[4])
    put(px, w, h, 22, 15, st[0])  # Vent hole
    put(px, w, h, 23, 15, st[4])
    put(px, w, h, 24, 15, st[5])
    hspan(px, w, h, 25, 26, 15, st[2])
    put(px, w, h, 27, 15, st[0])

    put(px, w, h, 17, 16, st[0])
    hspan(px, w, h, 18, 19, 16, st[2])
    hspan(px, w, h, 20, 21, 16, st[3])
    hspan(px, w, h, 22, 23, 16, st[1])
    put(px, w, h, 24, 16, st[4])
    put(px, w, h, 25, 16, st[2])
    put(px, w, h, 26, 16, st[0])

    # Chin / neck collar tucked behind front basket rim (y=17..18)
    for y in (17, 18):
        put(px, w, h, 18, y, st[0])
        hspan(px, w, h, 19, 21, y, st[3])
        hspan(px, w, h, 22, 24, y, st[2])
        put(px, w, h, 25, y, st[1])
        put(px, w, h, 26, y, st[0])

    # 4. HELMET 1 (Left foreground shiny steel knight helmet + sweeping red plume)
    # Red plume arching from crown clasp and sweeping down upper-left (y=1..12)
    hspan(px, w, h, 5, 9, 1, rd[0])

    hspan(px, w, h, 3, 4, 2, rd[0])
    hspan(px, w, h, 5, 7, 2, rd[5])
    hspan(px, w, h, 8, 9, 2, rd[4])
    hspan(px, w, h, 10, 11, 2, rd[0])

    put(px, w, h, 2, 3, rd[0])
    hspan(px, w, h, 3, 5, 3, rd[5])
    hspan(px, w, h, 6, 8, 3, rd[4])
    hspan(px, w, h, 9, 10, 3, rd[3])
    put(px, w, h, 11, 3, rd[2])
    put(px, w, h, 12, 3, rd[0])

    put(px, w, h, 1, 4, rd[0])
    hspan(px, w, h, 2, 3, 4, rd[4])
    hspan(px, w, h, 4, 7, 4, rd[3])
    put(px, w, h, 8, 4, rd[2])
    hspan(px, w, h, 9, 10, 4, rd[3])
    put(px, w, h, 11, 4, rd[0])

    put(px, w, h, 1, 5, rd[0])
    put(px, w, h, 2, 5, rd[4])
    hspan(px, w, h, 3, 4, 5, rd[3])
    put(px, w, h, 5, 5, rd[1])
    put(px, w, h, 6, 5, rd[2])

    put(px, w, h, 1, 6, rd[0])
    put(px, w, h, 2, 6, rd[4])
    put(px, w, h, 3, 6, rd[3])
    put(px, w, h, 4, 6, rd[2])
    put(px, w, h, 5, 6, rd[1])

    put(px, w, h, 1, 7, rd[0])
    put(px, w, h, 2, 7, rd[3])
    put(px, w, h, 3, 7, rd[2])
    put(px, w, h, 4, 7, rd[1])

    put(px, w, h, 2, 8, rd[0])
    put(px, w, h, 3, 8, rd[3])

    put(px, w, h, 1, 9, rd[0])
    put(px, w, h, 2, 9, rd[3])
    put(px, w, h, 3, 9, rd[1])

    put(px, w, h, 1, 10, rd[0])
    put(px, w, h, 2, 10, rd[2])
    put(px, w, h, 3, 10, rd[1])

    put(px, w, h, 2, 11, rd[0])
    put(px, w, h, 3, 11, rd[2])
    put(px, w, h, 2, 12, rd[0])

    # Helmet 1 steel skull & plume clasp (y=5..9)
    hspan(px, w, h, 7, 8, 5, st[0])
    put(px, w, h, 9, 5, sw[4])
    put(px, w, h, 10, 5, sw[2])
    hspan(px, w, h, 11, 13, 5, st[0])

    put(px, w, h, 6, 6, st[0])
    hspan(px, w, h, 7, 9, 6, st[6])
    put(px, w, h, 10, 6, cw[5])
    hspan(px, w, h, 11, 12, 6, st[5])
    put(px, w, h, 13, 6, st[4])
    put(px, w, h, 14, 6, st[0])

    put(px, w, h, 5, 7, st[0])
    hspan(px, w, h, 6, 8, 7, st[6])
    hspan(px, w, h, 9, 10, 7, cw[5])
    hspan(px, w, h, 11, 12, 7, st[5])
    hspan(px, w, h, 13, 14, 7, st[3])
    put(px, w, h, 15, 7, st[0])

    put(px, w, h, 4, 8, st[0])
    hspan(px, w, h, 5, 6, 8, st[5])
    hspan(px, w, h, 7, 9, 8, st[6])
    hspan(px, w, h, 10, 11, 8, st[5])
    hspan(px, w, h, 12, 13, 8, st[4])
    put(px, w, h, 14, 8, st[2])
    put(px, w, h, 15, 8, st[0])

    put(px, w, h, 4, 9, st[0])
    hspan(px, w, h, 5, 6, 9, st[4])
    hspan(px, w, h, 7, 10, 9, st[5])
    put(px, w, h, 11, 9, st[6])
    hspan(px, w, h, 12, 14, 9, st[4])
    put(px, w, h, 15, 9, st[2])
    put(px, w, h, 16, 9, st[0])

    # Helmet 1 visor brow plate (y=10)
    put(px, w, h, 4, 10, st[0])
    put(px, w, h, 5, 10, st[3])
    put(px, w, h, 6, 10, st[1])
    hspan(px, w, h, 7, 10, 10, st[5])
    put(px, w, h, 11, 10, cw[5])
    hspan(px, w, h, 12, 14, 10, st[4])
    put(px, w, h, 15, 10, st[3])
    put(px, w, h, 16, 10, st[0])

    # Helmet 1 visor dark eye slits + gleaming vertical center bridge (y=11)
    put(px, w, h, 4, 11, st[0])
    put(px, w, h, 5, 11, st[3])
    put(px, w, h, 6, 11, st[6])  # Hinge rivet
    hspan(px, w, h, 7, 10, 11, ink[0])   # Left visor slit
    put(px, w, h, 11, 11, cw[5])         # Vertical steel prow bar
    put(px, w, h, 12, 11, st[4])
    hspan(px, w, h, 13, 15, 11, ink[0])  # Right visor slit
    put(px, w, h, 16, 11, st[2])
    put(px, w, h, 17, 11, st[0])

    # Helmet 1 bright lower slit lip & sharp beak apex (y=12)
    put(px, w, h, 4, 12, st[0])
    put(px, w, h, 5, 12, st[3])
    put(px, w, h, 6, 12, st[1])
    hspan(px, w, h, 7, 10, 12, st[6])
    put(px, w, h, 11, 12, cw[5])
    put(px, w, h, 12, 12, st[5])
    hspan(px, w, h, 13, 15, 12, st[4])
    put(px, w, h, 16, 12, st[2])
    put(px, w, h, 17, 12, st[0])

    # Helmet 1 lower visor facets & breathing holes (y=13..15)
    put(px, w, h, 4, 13, st[0])
    hspan(px, w, h, 5, 6, 13, st[3])
    put(px, w, h, 7, 13, st[1])
    put(px, w, h, 8, 13, st[0])   # Vent hole
    put(px, w, h, 9, 13, st[5])
    put(px, w, h, 10, 13, st[0])  # Vent hole
    put(px, w, h, 11, 13, st[6])
    put(px, w, h, 12, 13, st[4])
    put(px, w, h, 13, 13, st[0])  # Vent hole
    put(px, w, h, 14, 13, st[3])
    hspan(px, w, h, 15, 16, 13, st[0])

    put(px, w, h, 5, 14, st[0])
    hspan(px, w, h, 6, 7, 14, st[3])
    put(px, w, h, 8, 14, st[1])
    put(px, w, h, 9, 14, st[0])   # Vent hole
    put(px, w, h, 10, 14, st[5])
    put(px, w, h, 11, 14, st[6])
    hspan(px, w, h, 12, 13, 14, st[3])
    put(px, w, h, 14, 14, st[2])
    put(px, w, h, 15, 14, st[0])

    put(px, w, h, 5, 15, st[0])
    hspan(px, w, h, 6, 8, 15, st[3])
    hspan(px, w, h, 9, 10, 15, st[1])
    put(px, w, h, 11, 15, st[5])
    hspan(px, w, h, 12, 13, 15, st[2])
    put(px, w, h, 14, 15, st[1])
    put(px, w, h, 15, 15, st[0])

    # Helmet 1 steel chin & gorget collar sitting into the basket (y=16..18)
    put(px, w, h, 5, 16, st[0])
    hspan(px, w, h, 6, 8, 16, st[4])
    hspan(px, w, h, 9, 11, 16, st[3])
    hspan(px, w, h, 12, 13, 16, st[2])
    put(px, w, h, 14, 16, st[0])

    put(px, w, h, 5, 17, st[0])
    hspan(px, w, h, 6, 9, 17, st[4])
    hspan(px, w, h, 10, 12, 17, st[3])
    hspan(px, w, h, 13, 14, 17, st[1])
    put(px, w, h, 15, 17, st[0])

    put(px, w, h, 6, 18, st[0])
    hspan(px, w, h, 7, 10, 18, st[3])
    hspan(px, w, h, 11, 13, 18, st[2])
    put(px, w, h, 14, 18, st[0])

    # 5. WOVEN BASKET FRONT BRAIDED RIM, CHECKERBOARD WEAVE & SIDE HANDLES
    def rim_top_y(x: int) -> int:
        if x in (3, 28):
            return 16
        if x in (4, 5, 26, 27):
            return 17
        if x in (6, 7, 8, 9, 22, 23, 24, 25):
            return 18
        return 19

    def basket_bounds(y: int) -> tuple[int, int]:
        if y <= 22:
            return (3, 28)
        if y <= 24:
            return (4, 27)
        if y <= 26:
            return (5, 26)
        return (6, 25)

    # Fill braided front rim + staggered 2x4 basketweave wall (y=16..28)
    for x in range(3, 29):
        rt = rim_top_y(x)
        # Rim top outline
        put(px, w, h, x, rt, wd[0])

        # 2px thick diagonal braided rim rope
        twist = (x - rt) % 3
        for dy in (1, 2):
            ry = rt + dy
            lx, rx = basket_bounds(ry)
            if not (lx < x < rx):
                continue
            if twist == 0:
                col = cd[2] if x <= 19 else wd[2]
            elif dy == 1:
                if x <= 12:
                    col = cd[6] if twist == 1 else cd[5]
                elif x <= 20:
                    col = cd[5] if twist == 1 else cd[4]
                else:
                    col = cd[3] if twist == 1 else cd[2]
            else:
                if x <= 12:
                    col = cd[5] if twist == 1 else cd[4]
                elif x <= 20:
                    col = cd[4] if twist == 1 else cd[3]
                else:
                    col = cd[2] if twist == 1 else wd[2]
            put(px, w, h, x, ry, col)

        # Under-rim overhang shadow line
        sy = rt + 3
        lx, rx = basket_bounds(sy)
        if lx < x < rx:
            put(px, w, h, x, sy, wd[2] if x <= 13 else wd[1])

        # Structured brick-offset checkerboard wicker courses down to y=26
        for wy in range(rt + 4, 27):
            lx, rx = basket_bounds(wy)
            if not (lx < x < rx):
                continue
            course = (wy - 21) // 2
            dy = (wy - 21) % 2
            bx = (x + course * 2) % 4
            if x <= 11:
                if bx == 0:
                    col = cd[2]
                elif dy == 0:
                    col = cd[6] if bx == 2 else cd[5]
                else:
                    col = cd[4]
            elif x <= 19:
                if bx == 0:
                    col = wd[2]
                elif dy == 0:
                    col = cd[5] if bx == 2 else cd[4]
                else:
                    col = cd[3]
            elif x <= 23:
                if bx == 0:
                    col = wd[1]
                elif dy == 0:
                    col = cd[3]
                else:
                    col = cd[2]
            else:
                if bx == 0:
                    col = wd[1]
                elif dy == 0:
                    col = cd[2]
                else:
                    col = wd[2]
            put(px, w, h, x, wy, col)

    # Braided bottom foot ring (y=27..28) & bottom dark outline (y=29)
    for x in range(7, 25):
        if x <= 12:
            c27 = cd[5] if x % 2 == 1 else cd[4]
            c28 = cd[3]
        elif x <= 19:
            c27 = cd[4] if x % 2 == 1 else cd[3]
            c28 = wd[3]
        else:
            c27 = cd[2] if x % 2 == 1 else wd[2]
            c28 = wd[1]
        put(px, w, h, x, 27, c27)
        put(px, w, h, x, 28, c28)
    hspan(px, w, h, 7, 24, 29, wd[0])

    # Crisp left & right outer basket outlines
    for y in range(16, 29):
        lx, rx = basket_bounds(y)
        put(px, w, h, lx, y, wd[0])
        put(px, w, h, rx, y, wd[0])

    # Two woven side ear handles with open 1px pass-through loops
    # Left handle (x=0..2, y=16..20)
    hspan(px, w, h, 1, 2, 16, wd[0])
    put(px, w, h, 0, 17, wd[0])
    put(px, w, h, 1, 17, cd[6])
    put(px, w, h, 2, 17, cd[5])
    put(px, w, h, 0, 18, wd[0])
    put(px, w, h, 1, 18, cd[5])
    clear_px(px, w, h, 2, 18)
    put(px, w, h, 0, 19, wd[0])
    put(px, w, h, 1, 19, cd[4])
    put(px, w, h, 2, 19, cd[3])
    hspan(px, w, h, 1, 2, 20, wd[0])

    # Right handle (x=29..31, y=16..20)
    hspan(px, w, h, 29, 30, 16, wd[0])
    put(px, w, h, 29, 17, cd[3])
    put(px, w, h, 30, 17, cd[2])
    put(px, w, h, 31, 17, wd[0])
    clear_px(px, w, h, 29, 18)
    put(px, w, h, 30, 18, cd[2])
    put(px, w, h, 31, 18, wd[0])
    put(px, w, h, 29, 19, wd[2])
    put(px, w, h, 30, 19, wd[1])
    put(px, w, h, 31, 19, wd[0])
    hspan(px, w, h, 29, 30, 20, wd[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dungeon-puzzle-jigsaw", (32, 16), draw_dungeon_puzzle_jigsaw()),
        ("fa-knights-helmet-cache", (32, 32), draw_knights_helmet_cache()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()