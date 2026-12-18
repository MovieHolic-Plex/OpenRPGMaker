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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for shades in PAL.values() for c in shades}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def pts(img: Image.Image, coords: list[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
    for x, y in coords:
        px(img, x, y, color)


def draw_river_ice_collar() -> Image.Image:
    """32x16 3/4 top-down river stone sitting in shallow water with jagged blue ice collar."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Shallow river water & blue ice ramps
    W0, W1, W2 = PAL["glass"][0], PAL["glass"][1], PAL["glass"][2]
    I0 = PAL["tile"][1]
    I1, I2, I3, I4 = PAL["glass"][3], PAL["glass"][4], PAL["glass"][5], PAL["glass"][6]
    CW3, CW4, CW5 = PAL["coolwhite"][3], PAL["coolwhite"][4], PAL["coolwhite"][5]
    WH6 = PAL["white"][6]

    # Rounded grey river boulder ramp
    S0, S1, S2, S3 = PAL["kuro"][0], PAL["kuro"][1], PAL["kuro"][2], PAL["kuro"][3]
    S4, S5, S6, S7 = PAL["kuro"][4], PAL["kuro"][5], PAL["kuro"][6], PAL["kuro"][7]

    # 1. Shallow river water base & jagged contact shadow pockets
    draw.polygon([(1, 8), (4, 8), (9, 12), (8, 14), (6, 14), (5, 13), (4, 10), (1, 9)], fill=W0)
    draw.polygon([(9, 11), (21, 11), (19, 13), (18, 14), (17, 15), (13, 15), (12, 14), (10, 13)], fill=W0)
    draw.polygon([(21, 11), (30, 8), (30, 9), (28, 11), (27, 12), (24, 14), (22, 14)], fill=W0)

    # Dark shallow water tone & horizontal water surface ripples
    pts(img, [(1, 9), (3, 10), (7, 14), (8, 13), (13, 14), (14, 15), (16, 15), (17, 14)], W1)
    pts(img, [(19, 13), (22, 13), (23, 14), (25, 13), (26, 12), (27, 11), (28, 10)], W1)
    pts(img, [(2, 10), (7, 13), (13, 13), (15, 14), (18, 13), (24, 13), (28, 11)], W2)

    # Detached floating ice shards in the shallow river water
    px(img, 2, 11, CW5)
    px(img, 3, 11, I3)
    px(img, 2, 12, I2)
    px(img, 3, 12, W1)
    pts(img, [(1, 12), (2, 13), (3, 13)], W0)

    px(img, 29, 6, CW4)
    px(img, 30, 6, I2)
    px(img, 29, 7, W1)
    px(img, 30, 7, W0)

    # 2. Jagged scalloped blue ice collar (top plane + vertical fractured cliffs)
    hline(img, 5, 6, 5, I0)
    pts(img, [(3, 6), (1, 7), (25, 5), (26, 5), (27, 6), (28, 7), (30, 8)], I0)

    # Three angular scalloped ice shelf lobes with sharp outer teeth
    draw.polygon([(2, 7), (6, 5), (10, 8), (8, 11), (5, 11), (4, 9), (2, 8)], fill=I3)
    draw.polygon([(9, 8), (22, 8), (19, 11), (16, 12), (14, 12), (12, 11)], fill=I3)
    draw.polygon([(21, 8), (24, 6), (26, 6), (29, 8), (26, 10), (23, 11)], fill=I2)

    # Carve deep V-notches exposing dark shallow water between the jagged front teeth
    pts(img, [(10, 11), (9, 12), (11, 13), (21, 11), (20, 12)], W1)
    pts(img, [(10, 12), (21, 12)], W2)
    pts(img, [(10, 13), (20, 13), (21, 13)], W0)

    # Top-left icy highlights on top plane of collar
    pts(img, [(3, 7), (4, 7), (5, 6), (3, 8), (4, 8), (5, 8), (5, 9), (6, 9), (6, 10)], I4)
    pts(img, [(12, 10), (14, 10), (14, 11), (16, 11), (18, 9), (23, 9), (25, 7)], I4)
    pts(img, [(23, 10), (24, 9), (26, 9), (28, 8)], I3)

    # Radial fracture lines across ice top plane
    draw.line([(8, 9), (9, 10)], fill=I1)
    draw.line([(16, 9), (17, 10)], fill=I1)
    draw.line([(26, 8), (27, 9)], fill=I1)

    # Vertical 2px front cliff thickness of broken blue ice
    pts(img, [(6, 12), (12, 12), (14, 13), (18, 12)], I4)
    pts(img, [(13, 12), (16, 13), (17, 12), (23, 12)], I3)
    pts(img, [(2, 8), (7, 12), (11, 12), (15, 13), (19, 12), (24, 12), (25, 11)], I2)
    pts(img, [(3, 9), (5, 12), (8, 12), (6, 13), (10, 10), (9, 11)], I1)
    pts(img, [(12, 13), (14, 14), (16, 14), (17, 13), (20, 11)], I1)
    pts(img, [(21, 10), (22, 12), (25, 12), (26, 11), (23, 13), (27, 10), (29, 9)], I1)

    # Chipped white forward edge along the jagged front perimeter
    pts(img, [(6, 11), (12, 11), (14, 12), (16, 12), (18, 11)], WH6)
    pts(img, [(2, 7), (5, 10), (7, 11), (13, 11), (15, 12), (17, 11)], CW5)
    pts(img, [(4, 6), (8, 10), (10, 9), (11, 11), (19, 11), (23, 11), (25, 10)], CW4)
    pts(img, [(21, 9), (22, 11), (24, 11), (26, 10), (29, 8)], CW3)

    # 3. Asymmetric rounded grey river stone with secondary right cobble shoulder
    draw.polygon(
        [
            (11, 1), (15, 1), (17, 2), (20, 3), (23, 4), (24, 5),
            (24, 7), (23, 8), (19, 8), (16, 9), (12, 9), (8, 8),
            (6, 7), (6, 5), (7, 4), (9, 2),
        ],
        fill=S0,
    )
    hline(img, 18, 20, 3, S0)
    px(img, 8, 3, S0)

    # Mid-dark grey stone body
    draw.polygon(
        [(10, 2), (16, 2), (17, 3), (22, 4), (23, 5), (23, 7), (20, 8), (9, 8), (7, 7), (7, 5), (8, 4)],
        fill=S3,
    )
    px(img, 23, 4, S0)

    # 3/4 top plane & top-left wet river stone highlights
    draw.polygon([(9, 3), (16, 2), (16, 5), (7, 5), (8, 4)], fill=S5)
    hline(img, 19, 21, 4, S5)
    px(img, 18, 4, S4)
    hline(img, 18, 20, 5, S4)
    hline(img, 12, 15, 5, S4)
    hline(img, 7, 9, 6, S4)

    hline(img, 11, 15, 2, S6)
    hline(img, 9, 15, 3, S6)
    hline(img, 8, 13, 4, S6)

    hline(img, 11, 13, 2, S7)
    px(img, 11, 3, S7)

    # Natural rocky crease & right/bottom wet river shading
    pts(img, [(17, 3), (17, 4), (16, 5)], S3)
    pts(img, [(17, 5), (15, 6), (16, 6), (21, 6), (22, 6), (23, 5)], S2)
    hline(img, 13, 18, 7, S2)
    px(img, 23, 6, S1)
    hline(img, 19, 23, 7, S1)
    px(img, 8, 7, S1)
    hline(img, 9, 21, 8, S1)
    pts(img, [(9, 8), (16, 8), (19, 8), (12, 9)], S0)

    # Jagged ice crust teeth gripping unevenly onto the wet dark base of the boulder
    pts(img, [(8, 8), (13, 9), (14, 8)], CW5)
    pts(img, [(7, 7), (11, 8)], CW4)
    pts(img, [(15, 8), (14, 9), (15, 9), (18, 9)], I4)
    pts(img, [(17, 9), (18, 8), (21, 8), (22, 7)], I3)
    px(img, 22, 8, I2)
    px(img, 16, 9, I1)

    return img


def draw_oyster_mushroom_fan() -> Image.Image:
    """32x16 3/4 top-down layered fan of slate-blue/pearl oyster mushrooms on a half-buried log."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Buried log, cut wood end, soil & moss ramps
    WD0, WD1, WD2, WD3, WD4, WD5 = (
        PAL["wood"][0], PAL["wood"][1], PAL["wood"][2],
        PAL["wood"][3], PAL["wood"][4], PAL["wood"][5],
    )
    CD3, CD5, CD6 = PAL["cedar"][3], PAL["cedar"][5], PAL["cedar"][6]
    SL0, SL2 = PAL["soil"][0], PAL["soil"][2]
    MS2, MS4 = PAL["moss"][2], PAL["moss"][4]

    # Slate-blue to pale pearl-grey oyster cap ramp
    CP0 = PAL["kawara"][0]
    CP1, CP2, CP3, CP4 = PAL["kawara"][2], PAL["kawara"][3], PAL["kawara"][4], PAL["kawara"][5]
    CP5, CP6 = PAL["ibushi"][6], PAL["ibushi"][7]

    # Thick ivory gills & stem ramp
    GL0, GL1, GL2, GL3, GL4, GL5, GL6 = (
        PAL["cream"][0], PAL["cream"][1], PAL["cream"][2], PAL["cream"][3],
        PAL["cream"][4], PAL["cream"][5], PAL["cream"][6],
    )

    # 1. Soft opaque ground contact shadow & buried-wood earth
    hline(img, 2, 11, 13, WD0)
    pts(img, [(2, 13), (7, 13), (9, 13)], SL0)
    hline(img, 5, 10, 14, SL0)
    pts(img, [(26, 11), (28, 11), (13, 14), (23, 13)], WD0)
    px(img, 27, 11, SL0)
    hline(img, 21, 22, 14, SL0)
    hline(img, 14, 20, 15, WD0)
    pts(img, [(14, 15), (20, 15)], SL0)

    # 2. Small half-buried horizontal log on the left (3/4 top-down cylinder + oval cut end)
    draw.polygon([(2, 5), (6, 3), (11, 3), (12, 12), (2, 12), (1, 11), (1, 6)], fill=WD0)
    draw.polygon([(5, 4), (10, 4), (11, 11), (5, 11)], fill=WD2)

    # Rough bark ridges, furrows & moss spot on top plane
    hline(img, 5, 9, 4, WD4)
    hline(img, 5, 6, 5, WD5)
    hline(img, 8, 9, 5, WD4)
    px(img, 10, 5, WD3)
    pts(img, [(6, 6), (7, 7)], WD4)
    px(img, 7, 6, WD5)
    pts(img, [(8, 6), (6, 7), (6, 9)], WD3)
    pts(img, [(6, 10), (5, 12), (9, 12), (11, 12)], WD1)
    px(img, 8, 12, WD2)
    pts(img, [(7, 12), (10, 12), (8, 13)], SL2)
    pts(img, [(6, 4), (7, 4)], MS4)
    pts(img, [(9, 3), (8, 4), (7, 5)], MS2)

    # Cut wood end-grain face on left end of log
    draw.line([(5, 6), (5, 10)], fill=WD1)
    px(img, 4, 11, WD1)
    draw.rectangle([2, 6, 4, 10], fill=CD5)
    hline(img, 2, 3, 11, CD5)
    pts(img, [(2, 6), (3, 6), (2, 7)], CD6)
    pts(img, [(3, 8), (3, 9), (4, 10), (2, 11)], CD3)

    # 3. Layer 1: Upper-back broad slate-blue oyster fan cap emerging from upper log
    draw.polygon(
        [(12, 1), (20, 1), (22, 2), (23, 3), (23, 4), (22, 5), (10, 5), (9, 4), (9, 3), (10, 2)],
        fill=CP0,
    )
    hline(img, 12, 16, 2, CP6)
    hline(img, 17, 19, 2, CP5)
    hline(img, 20, 21, 2, CP4)

    hline(img, 10, 11, 3, CP5)
    hline(img, 12, 15, 3, CP4)
    hline(img, 16, 19, 3, CP3)
    hline(img, 20, 22, 3, CP4)

    px(img, 10, 4, CP3)
    hline(img, 11, 13, 4, CP2)
    hline(img, 14, 17, 4, CP3)
    hline(img, 18, 21, 4, CP2)
    px(img, 22, 4, CP3)

    hline(img, 11, 12, 5, CP1)
    hline(img, 13, 15, 5, CP2)
    px(img, 14, 6, CP1)
    hline(img, 20, 21, 5, GL5)

    # 4. Layer 2: Right overlapping fan cap with ivory gills visible underneath
    draw.polygon([(24, 4), (27, 4), (29, 5), (30, 6), (30, 7), (26, 8), (22, 6), (21, 5)], fill=CP0)
    px(img, 21, 5, CP1)
    px(img, 22, 5, CP2)
    hline(img, 23, 25, 5, CP5)
    hline(img, 26, 27, 5, CP6)
    px(img, 28, 5, CP5)

    px(img, 23, 6, CP1)
    px(img, 24, 6, CP2)
    hline(img, 25, 27, 6, CP4)
    hline(img, 28, 29, 6, CP5)

    hline(img, 25, 27, 7, CP3)
    hline(img, 28, 29, 7, CP4)

    # Gills underneath Layer 2
    px(img, 26, 8, CP0)
    pts(img, [(27, 8), (29, 8), (27, 9)], GL5)
    pts(img, [(26, 9), (29, 9)], GL4)
    pts(img, [(28, 8), (27, 10)], GL2)
    px(img, 28, 9, GL1)
    pts(img, [(30, 8), (30, 9), (26, 10), (28, 10), (29, 10)], GL0)

    # 5. Layer 3: Mid-left smaller shelf fan cap sprouting from bark with gills underneath
    draw.polygon([(8, 6), (13, 6), (14, 7), (14, 8), (13, 9), (6, 9), (6, 8), (7, 7)], fill=CP0)
    hline(img, 8, 10, 7, CP6)
    hline(img, 11, 12, 7, CP5)
    px(img, 13, 7, CP4)

    px(img, 7, 8, CP3)
    hline(img, 8, 10, 8, CP4)
    hline(img, 11, 12, 8, CP3)
    px(img, 13, 8, CP4)

    px(img, 7, 9, CP1)
    px(img, 8, 9, CP2)
    hline(img, 9, 12, 9, CP0)

    # Short stem root & ivory gills under Layer 3
    px(img, 10, 10, GL6)
    pts(img, [(8, 10), (12, 10)], GL5)
    pts(img, [(7, 10), (8, 11)], GL4)
    pts(img, [(7, 11), (10, 11)], GL3)
    px(img, 11, 10, GL2)
    px(img, 9, 10, GL1)
    pts(img, [(9, 11), (11, 11)], GL0)

    # 6. Layer 4: Prominent upturned foreground cap exposing thick radiating ivory gills
    draw.polygon(
        [
            (15, 6), (22, 6), (24, 7), (25, 8), (25, 11), (24, 12), (22, 13),
            (20, 14), (14, 14), (13, 13), (12, 12), (12, 10), (13, 9), (14, 7),
        ],
        fill=CP0,
    )

    # Upturned slate-blue & pearl outer cap lip framing the exposed gill basin
    hline(img, 15, 17, 7, CP6)
    hline(img, 18, 20, 7, CP5)
    hline(img, 21, 22, 7, CP4)
    px(img, 23, 7, CP5)

    pts(img, [(15, 8), (23, 8), (24, 9), (16, 13), (18, 13)], CP4)
    pts(img, [(14, 8), (24, 8), (14, 9), (24, 10), (24, 11), (22, 12), (15, 13), (17, 13), (19, 13)], CP3)
    pts(img, [(23, 12), (14, 13), (20, 13)], CP2)

    # Decurrent white oyster stem base attaching into buried wood
    px(img, 13, 11, GL6)
    pts(img, [(13, 10), (14, 11), (14, 12)], GL5)
    px(img, 13, 12, GL4)
    pts(img, [(12, 11), (15, 12)], GL3)
    px(img, 12, 12, GL2)
    hline(img, 12, 13, 13, GL0)

    # Exposed fan of thick radiating ivory gills + warm gill grooves
    draw.polygon([(16, 8), (22, 8), (23, 9), (23, 11), (21, 12), (16, 12), (14, 10), (15, 9)], fill=GL5)

    # 5 thick bright ivory gill blades radiating from the left stem hub
    pts(img, [(16, 8), (15, 9), (14, 10)], GL6)
    pts(img, [(18, 8), (17, 9), (16, 10)], GL6)
    pts(img, [(20, 8), (20, 9), (18, 10), (15, 11)], GL6)
    pts(img, [(22, 9), (21, 10), (19, 11)], GL6)
    px(img, 22, 11, GL6)
    pts(img, [(16, 11), (18, 12), (23, 11), (21, 12)], GL4)

    # 4 crisp radial shadow grooves between the thick ivory gill blades
    pts(img, [(17, 8), (15, 10), (22, 8), (22, 10)], GL2)
    pts(img, [(16, 9), (19, 8), (19, 9), (17, 10)], GL1)
    pts(img, [(21, 9), (20, 10), (18, 11), (16, 12)], GL1)
    pts(img, [(21, 11), (19, 12)], GL1)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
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
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    _ = math.pi  # keep allowed standard module initialized cleanly

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-river-ice-collar", (32, 16), draw_river_ice_collar()),
        ("fa-oyster-mushroom-fan", (32, 16), draw_oyster_mushroom_fan()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()