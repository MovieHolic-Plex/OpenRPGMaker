import sys
import os
import math
import random
import pathlib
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def draw_rect(img, x0, y0, x1, y1, col):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    put_px(img, x, y, col)


def validate_image(img, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode must be RGBA, got {img.mode}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x},{y}) not in palette")


def draw_listening_trumpet():
    # 32x32 px: A fluted brass gramophone horn opens above a black record on a square walnut case,
    # with a chunky winding crank projecting from the right side.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    kuro = PAL["kuro"]
    brass = PAL["yellow"]
    steel = PAL["steel"]
    red = PAL["red"]
    ink = PAL["ink"]

    # 1. Contact shadow under walnut case and crank projection
    fill_ellipse(img, 14, 29, 12, 2.2, ink[0])
    draw_rect(img, 3, 29, 25, 30, ink[0])
    draw_rect(img, 5, 31, 23, 31, ink[1])
    draw_rect(img, 25, 28, 28, 29, ink[1])

    # 2. Square walnut case in 3/4 top-down view
    # Base plinth feet & bottom molding (y=27..29, x=3..24)
    draw_rect(img, 3, 27, 24, 29, wood[0])
    draw_rect(img, 4, 27, 23, 28, wood[2])
    draw_rect(img, 4, 27, 15, 27, wood[3])
    # Feet cutouts in middle
    draw_rect(img, 8, 29, 19, 29, ink[0])
    # Left & Right corner feet highlights
    draw_rect(img, 4, 28, 6, 29, wood[2])
    put_px(img, 4, 28, wood[3])
    draw_rect(img, 21, 28, 23, 29, wood[1])

    # Front vertical face of walnut case (y=20..26, x=4..23)
    draw_rect(img, 3, 19, 24, 27, wood[0])  # wood outline
    draw_rect(img, 4, 20, 23, 26, wood[2])  # main walnut body
    # Left lit bevel on front face
    draw_rect(img, 4, 20, 5, 26, wood[4])
    draw_rect(img, 6, 20, 12, 26, wood[3])
    # Right shaded side of front face
    draw_rect(img, 20, 20, 23, 26, wood[1])

    # Recessed decorative front panel & brass plaque
    draw_rect(img, 7, 21, 20, 25, wood[1])
    draw_rect(img, 8, 22, 19, 24, dwood[3])
    draw_rect(img, 8, 25, 19, 25, wood[3])  # bottom inner lip catching light
    # Small brass emblem plate on front
    draw_rect(img, 12, 22, 15, 24, brass[1])
    draw_rect(img, 12, 23, 14, 23, brass[3])
    put_px(img, 12, 22, brass[4])

    # Top plane of square walnut case (3/4 top-down: y=12..19, x=3..24)
    draw_rect(img, 3, 12, 24, 19, wood[0])  # outline
    draw_rect(img, 4, 13, 23, 18, wood[4])  # walnut deck top
    # Top-left lighting gradient on top plane
    draw_rect(img, 4, 13, 18, 14, wood[5])
    draw_rect(img, 4, 13, 11, 13, wood[6])
    draw_rect(img, 4, 15, 7, 18, wood[5])
    # Right/back shading on top deck
    draw_rect(img, 19, 15, 23, 18, wood[3])
    # Front molding ridge separating top plane and front face (y=19)
    draw_rect(img, 4, 19, 19, 19, wood[5])
    draw_rect(img, 4, 19, 11, 19, wood[6])
    draw_rect(img, 20, 19, 23, 19, wood[3])

    # 3. Black vinyl record on turntable platter (centered at 13.5, 15.5)
    # Felt platter rim peeking under record
    fill_ellipse(img, 13.5, 15.8, 7.6, 3.2, steel[1])
    # Black record (kuro ramp, no #000000)
    fill_ellipse(img, 13.5, 15.4, 7.2, 2.9, kuro[0])
    fill_ellipse(img, 13.5, 15.3, 6.4, 2.4, kuro[1])
    # Vinyl sheen grooves (diagonal top-left to bottom-right)
    put_px(img, 8, 14, kuro[3])
    put_px(img, 9, 14, kuro[4])
    put_px(img, 10, 14, kuro[3])
    put_px(img, 9, 15, kuro[2])
    put_px(img, 17, 16, kuro[3])
    put_px(img, 18, 16, kuro[4])
    put_px(img, 16, 17, kuro[2])
    put_px(img, 17, 17, kuro[3])
    # Red record center label & silver spindle
    draw_rect(img, 12, 15, 15, 16, red[2])
    put_px(img, 12, 15, red[4])
    put_px(img, 13, 15, steel[5])

    # 4. Chunky winding crank projecting from the right side (x=24..30)
    # Brass mounting escutcheon on right side of case
    draw_rect(img, 24, 21, 25, 24, brass[0])
    draw_rect(img, 24, 22, 25, 23, brass[3])
    # Horizontal shaft out to x=28
    draw_rect(img, 25, 21, 28, 23, steel[0])
    draw_rect(img, 25, 22, 28, 22, steel[4])
    # Vertical crank arm going up from y=22 to y=17
    draw_rect(img, 27, 16, 29, 22, steel[0])
    draw_rect(img, 28, 17, 28, 22, steel[4])
    put_px(img, 28, 17, steel[5])
    # Chunky wooden/brass handle grip projecting right (x=28..31, y=16..18)
    draw_rect(img, 28, 15, 31, 18, wood[0])
    draw_rect(img, 29, 16, 30, 17, wood[5])
    put_px(img, 29, 16, wood[6])
    put_px(img, 30, 17, wood[3])

    # 5. Tonearm & Back Bracket supporting the horn
    # Tonearm pickup resting on right side of record
    draw_rect(img, 16, 14, 19, 15, steel[0])
    put_px(img, 16, 14, steel[5])
    put_px(img, 17, 14, steel[4])
    put_px(img, 18, 14, steel[3])
    # Rear tonearm bracket curving from back of case up to horn neck
    draw_rect(img, 18, 8, 22, 13, brass[0])
    draw_rect(img, 19, 9, 21, 12, brass[2])
    put_px(img, 19, 9, brass[4])
    put_px(img, 19, 10, brass[3])

    # 6. Fluted Brass Gramophone Horn opening forward-left above the record
    # Horn elbow & narrow neck curving from back-right (20,8) up-left into bell
    # Draw outer silhouette in brass[0] first
    horn_poly = [
        (20, 9), (22, 7), (21, 4), (18, 2), (13, 1),
        (7, 1), (4, 3), (3, 7), (5, 11), (9, 13),
        (14, 12), (17, 10)
    ]
    d.polygon(horn_poly, fill=brass[0], outline=brass[0])

    # Shade exterior top/right bell body (fluted ribs!)
    # Base brass exterior fill
    inner_ext = [
        (19, 8), (21, 6), (20, 4), (17, 3), (13, 2),
        (10, 2), (13, 6), (15, 9), (17, 9)
    ]
    d.polygon(inner_ext, fill=brass[2])

    # Top lit curve & fluted exterior ridges
    # Ridge 1 (top-most highlight)
    d.line([(11, 2), (16, 2), (19, 4)], fill=brass[4])
    d.line([(12, 2), (15, 2)], fill=brass[5])
    # Fluted groove 1
    d.line([(13, 3), (17, 4), (20, 6)], fill=brass[3])
    # Ridge 2
    d.line([(14, 4), (18, 5), (20, 7)], fill=brass[4])
    # Lower shaded exterior curve
    d.line([(15, 7), (18, 8), (20, 8)], fill=brass[1])
    d.line([(16, 9), (18, 9)], fill=brass[1])

    # Fluted Bell Mouth opening toward front-left (center around x=9, y=7)
    # Scalloped / fluted outer petal rim of the bell
    flute_lobes = [
        (7, 2, 2.2, 1.5),
        (5, 4, 2.0, 1.8),
        (4, 7, 1.8, 2.0),
        (6, 10, 2.0, 1.8),
        (9, 12, 2.2, 1.5),
        (12, 11, 2.0, 1.6),
        (14, 8, 1.8, 2.0),
        (13, 5, 1.8, 1.8),
        (10, 2, 2.2, 1.5),
    ]
    for lx, ly, lrx, lry in flute_lobes:
        fill_ellipse(img, lx, ly, lrx + 0.7, lry + 0.7, brass[0])
    for lx, ly, lrx, lry in flute_lobes:
        fill_ellipse(img, lx, ly, lrx, lry, brass[3])

    # Interior cavity of the fluted brass bell
    fill_ellipse(img, 9.0, 7.2, 4.8, 4.8, brass[2])
    # Deep throat of the horn inside (offset slightly up-right toward neck)
    fill_ellipse(img, 10.5, 7.5, 3.0, 3.0, brass[1])
    fill_ellipse(img, 11.5, 7.8, 1.7, 1.7, brass[0])

    # Radial fluted ribs & highlights inside & along scalloped rim
    # Top-left rim catches bright light; inner bottom-right rim catches reflected bounce light
    # Scallop petal highlights on top and left
    put_px(img, 7, 1, brass[0])
    put_px(img, 6, 2, brass[5])
    put_px(img, 7, 2, brass[5])
    put_px(img, 8, 2, brass[4])
    put_px(img, 10, 2, brass[5])
    put_px(img, 11, 2, brass[4])

    put_px(img, 4, 4, brass[5])
    put_px(img, 5, 3, brass[5])
    put_px(img, 4, 6, brass[4])
    put_px(img, 4, 7, brass[4])
    put_px(img, 4, 8, brass[3])

    # Fluted ribs radiating from deep throat (11,8) to scalloped rim
    # Rib A (to top-left)
    d.line([(9, 6), (7, 3)], fill=brass[4])
    # Groove A
    d.line([(10, 5), (9, 3)], fill=brass[1])
    # Rib B (to left)
    d.line([(8, 7), (5, 6)], fill=brass[4])
    # Groove B
    d.line([(8, 8), (5, 8)], fill=brass[1])
    # Rib C (to bottom-left)
    d.line([(9, 9), (6, 10)], fill=brass[3])
    # Groove C
    d.line([(10, 10), (8, 11)], fill=brass[1])
    # Rib D (to bottom)
    d.line([(11, 10), (10, 12)], fill=brass[4])
    # Rib E (right inner wall catching top-left light!)
    d.line([(12, 5), (13, 4)], fill=brass[4])
    d.line([(13, 6), (14, 6)], fill=brass[5])
    d.line([(13, 8), (14, 8)], fill=brass[4])
    d.line([(12, 10), (13, 11)], fill=brass[3])

    # Clean outer brass[0] outline on scalloped bell edge so no bright pixel leaks without outline
    rim_outline = [
        (6, 1), (7, 1), (8, 1), (10, 1), (11, 1),
        (5, 2), (4, 3), (3, 4), (3, 6), (3, 7), (3, 8),
        (4, 9), (4, 10), (5, 11), (6, 12), (8, 12), (9, 13), (10, 13),
        (12, 12), (13, 12), (14, 10), (15, 9), (15, 7), (15, 6)
    ]
    for rx, ry in rim_outline:
        put_px(img, rx, ry, brass[0])

    return img


def draw_spool_map():
    # 48x32 px: A broad parchment map lies partly unrolled between two thick blue rollers,
    # exposing a solid green island and a forked blue river above the curled near edge.
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    blue = PAL["blue"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    foliage = PAL["foliage"]
    wood = PAL["wood"]
    brass = PAL["yellow"]
    ink = PAL["ink"]

    # Layout:
    # Two thick horizontal-ish or left/right vertical-perspective rollers?
    # Wait: "lies partly unrolled between two thick blue rollers, exposing a solid green island
    # and a forked blue river above the curled near edge."
    # Let's check geometry carefully!
    # If there is a "curled near edge" (at the front/bottom of the map, or between left and right rollers):
    # Wait: In a scroll map unrolled LEFT-TO-RIGHT between two thick blue rollers (left roller and right roller),
    # the broad parchment sheet spans horizontally between the left blue roller (x=3..11) and right blue roller (x=36..44),
    # AND its front/near bottom edge curls up slightly ("above the curled near edge"), OR the two thick blue rollers are at left & right!
    # Wait—what if the two rollers are TOP and BOTTOM vs LEFT and RIGHT?
    # Let's re-read carefully:
    # "A broad parchment map lies partly unrolled between two thick blue rollers, exposing a solid green island and a forked blue river above the curled near edge."
    # Notice:
    # 1) Sprite size is 48x32 px (WIDE landscape: 48 wide, 32 tall!).
    # 2) If rollers are on the LEFT and RIGHT sides (running front-to-back in 3/4 perspective, like two vertical/foreshortened scroll spools resting horizontally on a table), then:
    #    - Left thick blue roller at x=3..11, y=4..27
    #    - Right thick blue roller at x=36..44, y=4..27
    #    - Broad parchment map sheet spanning x=10..37, y=5..26 between the two thick blue rollers!
    #    - And along the bottom/front edge of the parchment sheet (y=22..27, x=11..36), the parchment has a "curled near edge" (a front lip curling slightly up/under with thickness and 3/4 front face), and ABOVE that curled near edge lies the exposed map surface (y=6..22) showing a solid green island and a forked blue river!
    # Wait: what if rollers were top (far) and bottom (near)? If the bottom roller WERE the near edge, you wouldn't have BOTH "between two thick blue rollers" AND "above the curled near edge" (or the bottom parchment edge curls into the near roller, or left/right spools have a curled bottom parchment edge).
    # Wait—let's think! Could a scroll have left and right rollers AND a curled near edge?
    # YES! Old library scroll maps on two side spools often curl slightly upward along their unrolled bottom/near margin! Even better: when unrolled between two thick side rollers (left spool and right spool), the parchment feeds off the bottom/top of the two thick blue fabric/lacquered scroll cylinders, and the near (front) edge of the parchment curls up slightly into a crisp rolled/curled lip showing the cream underside and front depth!
    # Wait—let's also check: what if someone meant two horizontal rollers (back roller and front roller) where a loose tail curls at the near edge, OR left and right thick blue rollers?
    # Let's compare how clearly both read at 48x32 in 3/4 top-down view:
    # Case A (Left & Right thick blue rollers):
    # - Left roller (x=2..11, y=4..28): thick 3D cylinder lying front-to-back in 3/4 view! You see its rounded top barrel, thick blue cloth/enamel wrapping, wooden/brass end-knobs (finials) at back (y=2..4) and front circular face (y=23..28)! That unmistakably reads as a thick 3D blue roller in 3/4 top-down view!
    # - Right roller (x=36..45, y=4..28): matching thick blue scroll cylinder with rolled parchment layers visible inside the front end-cap and brass/wood finial!
    # - Between them (x=11..36): a broad 26px-wide parchment map! At 26x18 px of flat parchment, there is generous room for a rich, unmistakable solid green island (with coastline shading & highlands) and a crisp forked blue river (main river splitting into two clear branches across the island/parchment), right above a distinct 3D curled near edge (y=22..27) along the front of the parchment!
    # Let's verify every phrase against Case A:
    # - "48x32 px": fills ~44x28 of the 48x32 canvas!
    # - "A broad parchment map": 26px broad map expanse in the center!
    # - "lies partly unrolled between two thick blue rollers": thick blue scroll cylinders flanking left and right, visibly wound with parchment coils!
    # - "exposing a solid green island and a forked blue river": super legible green island + Y-forked blue river!
    # - "above the curled near edge": the front/bottom edge of the parchment map curls upward into a 3D lip across x=11..36, y=22..27, giving great 3/4 front-face depth as required by Rule 1!

    # 1. Contact shadow beneath both rollers and the parchment sheet
    draw_rect(img, 3, 28, 44, 29, ink[0])
    draw_rect(img, 5, 30, 11, 30, ink[0])
    draw_rect(img, 36, 30, 42, 30, ink[0])
    draw_rect(img, 11, 27, 36, 28, ink[1])

    # 2. Broad Parchment Map middle plane (x=10..37, y=5..26)
    # Far edge outline
    draw_rect(img, 10, 5, 37, 26, cream[0])
    # Flat unrolled top map plane (y=6..21, x=11..36)
    draw_rect(img, 11, 6, 36, 21, cream[5])
    # Subtle parchment aging & lighting: brighter top-left, warmer mid-right, shadow near rollers
    draw_rect(img, 13, 6, 28, 9, cream[6])
    draw_rect(img, 13, 10, 22, 14, cream[6])
    draw_rect(img, 29, 12, 35, 21, cream[4])
    # Trough shadows where parchment tucks under the thick left & right rollers
    draw_rect(img, 11, 6, 11, 21, cream[2])
    draw_rect(img, 12, 6, 12, 21, cream[3])
    draw_rect(img, 35, 6, 35, 21, cream[3])
    draw_rect(img, 36, 6, 36, 21, cream[1])

    # Faint cartographic compass/grid accents on parchment
    for gx in (15, 32):
        put_px(img, gx, 8, cream[3])
        put_px(img, gx, 18, cream[3])
    # Tiny compass cross at top-right of parchment (32, 8)
    put_px(img, 32, 7, cream[2])
    put_px(img, 32, 9, cream[2])
    put_px(img, 31, 8, cream[2])
    put_px(img, 33, 8, cream[2])

    # 3. Solid Green Island on the parchment (x=15..32, y=7..20)
    # Coastline / shallow water tint ring around island
    island_pts = [
        (18, 8), (23, 7), (28, 8), (31, 11), (32, 15),
        (29, 19), (24, 20), (18, 19), (15, 16), (15, 11)
    ]
    # Coastal parchment stain / contour line
    d.polygon([(x, y + 1) for (x, y) in island_pts], fill=cream[3])
    # Island dark green coastline outline (foliage[0]/foliage[1])
    d.polygon(island_pts, fill=foliage[3], outline=foliage[1])

    # Interior solid green landmass shading (top-left lighter, bottom-right deeper green)
    inner_island = [
        (19, 9), (23, 8), (27, 9), (30, 12), (30, 15),
        (28, 18), (24, 19), (19, 18), (16, 15), (16, 12)
    ]
    d.polygon(inner_island, fill=foliage[4])
    # Highland light green crest on upper-left of island
    highland = [(18, 10), (22, 9), (25, 10), (24, 13), (19, 14), (17, 12)]
    d.polygon(highland, fill=foliage[5])
    put_px(img, 20, 10, foliage[6])
    put_px(img, 21, 10, foliage[6])
    put_px(img, 19, 11, foliage[6])
    # Shaded southeast coast of island
    d.line([(25, 19), (28, 18), (30, 16), (31, 13)], fill=foliage[2])

    # 4. Forked Blue River cutting clearly across the island & map above the curled near edge
    # Starts as a wide trunk at southern/left coast (x=19, y=20), flows north-east to fork at (23, 14),
    # splitting into:
    #   - North-west branch up to (20, 8)
    #   - East/North-east branch out to (30, 11)
    # Carve riverbanks slightly with dark border so blue pops crisply against green
    river_trunk = [(19, 20), (20, 19), (20, 18), (21, 17), (22, 16), (22, 15), (23, 14)]
    branch_nw = [(23, 14), (22, 13), (22, 12), (21, 11), (21, 10), (20, 9), (20, 8)]
    branch_ne = [(23, 14), (24, 14), (25, 13), (26, 13), (27, 12), (28, 12), (29, 11), (30, 11)]

    # River dark bank shadow (1px offset)
    for rx, ry in river_trunk + branch_nw + branch_ne:
        put_px(img, rx - 1, ry, foliage[1])
        if ry < 20:
            put_px(img, rx + 1, ry, foliage[2])

    # Draw 2px-wide river trunk & main fork in vivid blue shades
    for rx, ry in river_trunk:
        put_px(img, rx, ry, blue[2])
        put_px(img, rx + 1, ry, blue[4])
    put_px(img, 19, 20, blue[3])
    put_px(img, 20, 20, blue[5])  # river mouth highlight

    for rx, ry in branch_nw:
        put_px(img, rx, ry, blue[3])
        put_px(img, rx + 1, ry, blue[5])
    for rx, ry in branch_ne:
        put_px(img, rx, ry, blue[3])
        put_px(img, rx, ry + 1, blue[4])
    # Fork junction pool highlight
    put_px(img, 23, 14, blue[5])
    put_px(img, 23, 15, blue[4])

    # 5. Curled Near Edge of the parchment map (y=21..27, x=11..36)
    # The front margin curls upward & forward like a 3D cylindrical lip along the bottom!
    # Inner shadow crease just behind the upward curl (y=21)
    draw_rect(img, 12, 21, 35, 21, cream[2])
    # Top highlight of the curled lip rolling up toward viewer (y=22..23)
    draw_rect(img, 11, 22, 36, 22, cream[0])  # crisp curl upper edge line
    draw_rect(img, 12, 22, 34, 22, cream[6])  # bright lit crest of curl
    draw_rect(img, 11, 23, 36, 23, cream[5])  # cream underside curving forward
    draw_rect(img, 14, 23, 29, 23, cream[6])
    # Curved front face of the curled near edge (y=24..26) showing depth
    draw_rect(img, 11, 24, 36, 24, cream[3])
    draw_rect(img, 11, 25, 36, 25, cream[2])
    draw_rect(img, 11, 26, 36, 26, cream[0])  # bottom outline of curled edge
    # Subtle curl end-spirals where near edge meets the rollers
    put_px(img, 11, 23, cream[3])
    put_px(img, 11, 24, cream[1])
    put_px(img, 36, 23, cream[2])
    put_px(img, 36, 24, cream[1])

    # 6. Two Thick Blue Rollers (Left x=2..11, Right x=36..45) in 3/4 top-down view
    def draw_roller(x_left, is_left):
        # x_left..x_left+9 (10px wide thick scroll cylinder!)
        x0 = x_left
        x1 = x_left + 9
        xc = (x0 + x1) / 2.0

        # Back wooden/brass spindle finial peeking at top (y=2..4)
        draw_rect(img, x0 + 3, 2, x0 + 6, 4, wood[0])
        draw_rect(img, x0 + 4, 3, x0 + 5, 4, brass[3])
        put_px(img, x0 + 4, 2, brass[4])

        # Main thick blue cylindrical barrel (y=4..24)
        draw_rect(img, x0, 5, x1, 24, blue[0])  # outer dark blue outline
        # Rounded top shoulder of blue cylinder (y=4..6)
        draw_rect(img, x0 + 1, 4, x1 - 1, 5, blue[0])
        draw_rect(img, x0 + 2, 4, x1 - 2, 4, blue[0])
        draw_rect(img, x0 + 2, 5, x1 - 2, 5, blue[3])

        # Horizontal cylindrical shading across barrel width (x0+1 .. x1-1)
        # Light from top-left: left side of cylinder bright, right side deep blue
        shades = [blue[2], blue[4], blue[5], blue[4], blue[3], blue[2], blue[1], blue[1]]
        for i, col in enumerate(shades):
            cx = x0 + 1 + i
            draw_rect(img, cx, 6, cx, 23, col)

        # Extra top-left specular sheen along upper barrel
        draw_rect(img, x0 + 2, 6, x0 + 3, 14, blue[5])
        # Subtle decorative woven/turned bands on the blue roller
        for by in (8, 18):
            draw_rect(img, x0 + 1, by, x1 - 1, by, blue[1])
            put_px(img, x0 + 2, by, blue[3])
            put_px(img, x0 + 3, by, blue[4])

        # Front circular/oval end-face of the thick roller in 3/4 perspective (y=21..27)
        # Shows thick blue outer jacket, tightly coiled cream parchment rings, and brass/wood spindle core!
        fill_ellipse(img, xc, 24.0, 4.8, 3.2, blue[0])
        fill_ellipse(img, xc, 24.0, 3.9, 2.4, blue[2])
        # Top-left rim highlight on blue roller mouth
        put_px(img, x0 + 2, 22, blue[4])
        put_px(img, x0 + 3, 21, blue[5])
        put_px(img, x0 + 4, 21, blue[4])
        # Coiled parchment layers visible inside the thick blue roller end
        fill_ellipse(img, xc, 24.2, 2.8, 1.7, cream[1])
        fill_ellipse(img, xc, 24.2, 2.2, 1.3, cream[4])
        put_px(img, int(xc - 1), 24, cream[5])
        # Center wooden/brass dowel knob projecting forward at y=25..28
        draw_rect(img, x0 + 3, 24, x0 + 6, 28, wood[0])
        draw_rect(img, x0 + 4, 25, x0 + 5, 27, brass[2])
        put_px(img, x0 + 4, 25, brass[4])
        put_px(img, x0 + 4, 26, brass[3])
        put_px(img, x0 + 5, 27, brass[1])

    draw_roller(2, True)
    draw_roller(36, False)

    return img


def draw_reading_lamp():
    # 32x32 px: A wide half-cylinder of green glass tilts down on a stout curved brass neck,
    # with its cream underside visible above a heavy oval floor base.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    green = PAL["green"]
    teal = PAL["teal"]
    brass = PAL["yellow"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # Composition (32x32, 3/4 top-down floor/table reading lamp):
    # - Heavy oval base at bottom: centered at (16, 25.5), rx=10.5, ry=4.2 (y=21..30, x=5..27)
    #   Thick stepped brass/weighted base with clear top oval plane + chunky front skirt!
    # - Stout curved brass neck: rises from rear-center of base (17..20, 22), curves stoutly up and back
    #   to (20..23, 12..17) and arches forward into the shade yoke at (16..19, 8..11).
    # - Wide half-cylinder of green glass shade (banker's reading lamp shade!):
    #   Spanning wide horizontally x=3..27 (25px wide!), y=2..15.
    #   Tilted forward/downward toward the viewer-left so we clearly see:
    #   1) Its curved glossy green glass top half-cylinder surface (y=2..10) with rich emerald shading & specular streak
    #   2) Its cream-cased glass underside / glowing interior cavity visible underneath the tilted front lip (y=10..14, x=5..25),
    #      plus a warm glowing bulb highlight tucked under the lip!

    # 1. Soft opaque contact shadow under the heavy oval base
    fill_ellipse(img, 16.0, 27.2, 11.5, 3.8, ink[0])
    fill_ellipse(img, 16.5, 27.8, 10.5, 3.2, ink[1])

    # 2. Heavy Oval Base in 3/4 top-down view (x=5..26, y=21..29)
    # Outer dark brass/bronze silhouette (bottom rim + vertical thickness + top oval)
    fill_ellipse(img, 16.0, 26.2, 10.2, 3.4, brass[0])
    fill_ellipse(img, 16.0, 25.2, 10.2, 3.4, brass[0])
    draw_rect(img, 6, 25, 26, 26, brass[0])

    # Heavy front vertical rim/skirt of the oval base (y=25..28)
    fill_ellipse(img, 16.0, 25.8, 9.3, 2.7, brass[1])
    # Horizontal metallic sheen on front rim (brighter left-center, darker right)
    for x in range(8, 25):
        for y in range(25, 29):
            if img.getpixel((x, y)) == brass[1]:
                if x < 12:
                    put_px(img, x, y, brass[3])
                elif x < 17:
                    put_px(img, x, y, brass[2])
                else:
                    put_px(img, x, y, brass[1])
    put_px(img, 10, 26, brass[4])
    put_px(img, 11, 26, brass[4])

    # Top plane of heavy oval base (y=21..26)
    fill_ellipse(img, 16.0, 24.4, 9.2, 2.6, brass[2])
    # Lit top-left crescent on oval top plane
    fill_ellipse(img, 14.5, 24.0, 6.8, 1.9, brass[3])
    fill_ellipse(img, 12.8, 23.7, 4.0, 1.1, brass[4])
    put_px(img, 11, 23, brass[5])
    put_px(img, 12, 23, brass[5])

    # Stepped inner collar / pedestal ring on top of the oval base (centered at 17, 23.8)
    fill_ellipse(img, 17.0, 24.0, 4.5, 1.6, brass[0])
    fill_ellipse(img, 17.0, 23.6, 3.7, 1.2, brass[2])
    put_px(img, 15, 23, brass[4])
    put_px(img, 16, 23, brass[4])
    # Tiny pull-chain bead or switch button on left of base collar
    put_px(img, 12, 24, brass[0])
    put_px(img, 12, 23, brass[5])

    # 3. Stout Curved Brass Neck rising from base collar and arching into shade
    # Stout 4-5px thick curved gooseneck arching out to the right/back (x=16..23, y=10..23)
    # so the space under the cream underside stays clean and unmistakable!
    neck_outer = [
        (15, 23), (15, 19), (17, 16), (18, 13), (17, 10),
        (21, 9), (23, 12), (23, 16), (21, 20), (19, 23)
    ]
    d.polygon(neck_outer, fill=brass[0], outline=brass[0])

    neck_inner = [
        (16, 22), (16, 19), (18, 16), (19, 13), (18, 10),
        (20, 10), (22, 12), (22, 16), (20, 20), (18, 22)
    ]
    d.polygon(neck_inner, fill=brass[2])

    # Curved specular highlight along upper-left edge of stout brass neck
    neck_hi = [(16, 21), (16, 19), (17, 17), (18, 15), (19, 13), (19, 11)]
    for nx, ny in neck_hi:
        put_px(img, nx, ny, brass[4])
    put_px(img, 18, 15, brass[5])
    put_px(img, 19, 13, brass[5])
    # Deeper shadow along inner/right curve of neck
    for nx, ny in [(19, 22), (20, 20), (21, 18), (22, 15), (22, 13)]:
        put_px(img, nx, ny, brass[1])

    # Brass collar ring mid-neck for mechanical detail
    draw_rect(img, 16, 18, 21, 19, brass[0])
    draw_rect(img, 17, 18, 20, 18, brass[4])
    put_px(img, 17, 18, brass[5])

    # 4. Wide Half-Cylinder of Green Glass Shade (tilted down, with cream underside visible!)
    # Width: x=3..28 (26px wide!), Height: y=2..15.
    # Because it tilts forward and slightly down-left in 3/4 view:
    # - Back arched edge of half-cylinder runs from x=5..26 at y=2..5
    # - Left end-cap of half-cylinder (semi-oval arch with brass end-plate) at x=3..6, y=4..13
    # - Right end-cap of half-cylinder at x=25..28, y=5..14
    # - Front upper lip of the green glass hood runs across x=5..26 at y=9..10
    # - Underneath that front lip (y=10..14, x=5..26) is the wide open half-cylinder mouth,
    #   revealing the bright CREAM cased-glass underside curving back to the lower rear rim at y=14!

    # 4a. Lower rear rim & Cream Underside cavity (drawn first so upper green hood overlaps cleanly)
    # Outline of the underside opening (x=4..27, y=9..15)
    underside_poly = [
        (4, 11), (6, 9), (25, 10), (27, 12),
        (26, 14), (23, 15), (7, 14), (4, 13)
    ]
    d.polygon(underside_poly, fill=cream[0], outline=cream[0])

    # Fill cream interior of the half-cylinder underside (warm glowing cased-glass lining)
    underside_fill = [
        (5, 11), (7, 10), (24, 10), (26, 12),
        (25, 13), (22, 14), (7, 13), (5, 12)
    ]
    d.polygon(underside_fill, fill=cream[4])

    # Gradient inside cream underside: brightest near center bulb, deeper warm cream toward edges/rear
    draw_rect(img, 7, 10, 23, 12, cream[5])
    draw_rect(img, 10, 10, 20, 12, cream[6])
    # Warm bulb glow tucked inside center of cream shade
    draw_rect(img, 13, 10, 17, 11, PAL["white"][6])
    put_px(img, 12, 11, brass[5])
    put_px(img, 18, 11, brass[5])
    # Rear lower edge of the tilted shade behind the cream cavity
    d.line([(6, 13), (22, 14), (25, 13)], fill=cream[3])
    d.line([(6, 14), (23, 15), (26, 14)], fill=green[0])

    # 4b. Upper Green Glass Half-Cylinder Hood (tilted downward)
    # Main emerald green dome silhouette (x=3..28, y=2..12)
    hood_poly = [
        (6, 2), (24, 3), (27, 5), (28, 9), (27, 12),
        (25, 10), (6, 9), (4, 11), (3, 8), (4, 4)
    ]
    d.polygon(hood_poly, fill=green[0], outline=green[0])

    # Curved green glass body bands (running horizontally along the half-cylinder axis,
    # slight 1px tilt from left y to right y+1 for dynamic 3/4 perspective!)
    for x in range(4, 28):
        shift = 1 if x >= 17 else 0
        # Back-top curve of cylinder
        put_px(img, x, 3 + shift, green[3])
        # Bright glossy upper-front slope catching top-left light
        put_px(img, x, 4 + shift, green[4])
        put_px(img, x, 5 + shift, green[5])
        # Mid green glass body
        put_px(img, x, 6 + shift, green[3])
        put_px(img, x, 7 + shift, green[2])
        # Lower front slope just above front brass/glass lip
        put_px(img, x, 8 + shift, green[1])

    # Extra crisp glass specular reflection bar on top-left of green glass cylinder
    draw_rect(img, 7, 4, 15, 4, green[5])
    draw_rect(img, 8, 5, 13, 5, PAL["coolwhite"][5])
    put_px(img, 14, 5, green[5])
    put_px(img, 15, 5, green[5])
    # Secondary smaller glass glint
    put_px(img, 18, 6, green[5])
    put_px(img, 19, 6, green[4])

    # Darker emerald shading toward the right end of cylinder
    for y in range(4, 11):
        for x in range(23, 27):
            c = img.getpixel((x, y))
            if c in (green[3], green[4]):
                put_px(img, x, y, green[2])
            elif c == green[2]:
                put_px(img, x, y, green[1])

    # Re-establish clean green[0] outer contour & front lip separating green top from cream underside
    d.line([(6, 2), (16, 2)], fill=green[0])
    d.line([(17, 3), (24, 3)], fill=green[0])
    d.line([(6, 9), (16, 9)], fill=green[0])
    d.line([(17, 10), (25, 10)], fill=green[0])

    # 4c. Brass Side End-Caps & Top Mounting Knuckle on the Half-Cylinder Shade
    # Left curved end-cap rim (x=3..5, y=4..12) in brass so the half-cylinder profile reads instantly!
    left_cap = [(5, 3), (4, 4), (3, 7), (3, 10), (4, 12), (5, 11), (4, 8), (5, 5)]
    for lx, ly in left_cap:
        put_px(img, lx, ly, brass[0])
    put_px(img, 4, 5, brass[4])
    put_px(img, 4, 6, brass[5])
    put_px(img, 4, 7, brass[4])
    put_px(img, 4, 8, brass[3])
    put_px(img, 4, 9, brass[2])
    # Central brass pivot screw on left end-cap
    put_px(img, 5, 7, brass[4])

    # Right curved end-cap rim (x=26..28, y=5..13) shaded darker
    right_cap = [(25, 4), (27, 5), (28, 8), (28, 11), (27, 13), (26, 12)]
    for rx, ry in right_cap:
        put_px(img, rx, ry, brass[0])
    put_px(img, 27, 6, brass[3])
    put_px(img, 27, 7, brass[2])
    put_px(img, 27, 8, brass[2])
    put_px(img, 27, 9, brass[1])
    put_px(img, 27, 10, brass[1])

    # Brass top saddle/clamp connecting the curved neck to the back/top of the shade (x=15..19, y=2..4)
    draw_rect(img, 15, 2, 19, 3, brass[0])
    draw_rect(img, 16, 2, 18, 2, brass[4])
    put_px(img, 16, 2, brass[5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-library-listening-trumpet": (draw_listening_trumpet(), (32, 32)),
        "fa-library-spool-map": (draw_spool_map(), (48, 32)),
        "fa-library-reading-lamp": (draw_reading_lamp(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()