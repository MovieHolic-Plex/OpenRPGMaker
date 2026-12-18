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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGBS = set((c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp)


def verify_sprite(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {name}")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Invalid RGB {(r, g, b)} at ({x},{y}) in {name}")


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)


def hline(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def draw_lap_desk_case():
    """
    32x16 px. Portable walnut writing case unfolded on floor.
    Two wedge-shaped halves meet along central hinge (x=15..16), forming one
    sloped green felt writing surface facing forward/upward, with walnut rims,
    top pen trough/inkwell, front low wedge lip, side wedge profile, and brass hardware.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    W = PAL["wood"]
    G = PAL["green"]
    Y = PAL["yellow"]
    S = PAL["ink"]
    K = PAL["cream"]
    GL = PAL["glass"]

    # Contact shadow under and slightly down-right of the unfolded case
    hline(img, 3, 29, 14, S[0])
    hline(img, 4, 28, 15, S[1])
    put(img, 29, 13, S[0])
    put(img, 30, 12, S[0])
    put(img, 30, 13, S[1])

    # Unfolded case geometry in 3/4 top-down:
    # Back/upper half (taller wedge rear) & Front/lower half (sloping down toward viewer),
    # OR unfolded left-to-right / back-to-front:
    # Two halves unfolded back-to-front (classic lap desk opens forward so upper box + lower flap
    # form one continuous sloped green felt writing plane, while left & right sides show the dual-wedge profile!).
    # Wait: let's also make the hinge seam clearly show the two wedge-shaped halves meeting seamlessly!
    # Back edge: y=1..2 (x=4..27), sloping slightly outward to front x=2..29 at y=11, front face y=11..13.

    # Outer walnut body silhouette (top sloped frame + side wedge walls + front low lip)
    # Top back edge y=1
    hline(img, 4, 27, 1, W[0])
    # Side outer outlines (tapering slightly wider toward front for subtle 3/4 grounding, or crisp straight sides with side depth)
    # Left walnut wall (lit from top-left) and right walnut wall (shaded)
    for y in range(2, 11):
        # Slight perspective flare: xL=3 at top..2 at bottom, xR=28 at top..29 at bottom
        xL = 3 if y < 6 else 2
        xR = 28 if y < 6 else 29
        hline(img, xL, xR, y, W[3])
        put(img, xL, y, W[0])
        put(img, xR, y, W[0])

    # Front vertical lip of the lower wedge (y=11..13, x=2..29)
    rect(img, 2, 11, 29, 13, W[2])
    hline(img, 2, 29, 13, W[0])  # bottom outline of walnut front
    vline(img, 2, 11, 13, W[0])
    vline(img, 29, 11, 13, W[0])

    # Top back wooden header bar (pen tray & inkwell compartment at top of upper wedge: y=2..3)
    hline(img, 4, 27, 2, W[5])
    hline(img, 4, 27, 3, W[4])
    # Top-left highlight on walnut header
    hline(img, 4, 15, 2, W[6])

    # Recessed pen groove (x=6..21, y=2..3) and tiny square glass/brass inkwell (x=23..25, y=2..3)
    hline(img, 6, 20, 2, W[1])
    hline(img, 6, 20, 3, W[2])
    # Small brass nib/pen resting in groove
    hline(img, 8, 16, 2, K[4])
    put(img, 17, 2, Y[4])
    # Inkwell compartment on right of top bar
    rect(img, 22, 2, 25, 3, W[1])
    put(img, 23, 2, GL[5])
    put(img, 24, 2, GL[3])
    put(img, 23, 3, Y[3])
    put(img, 24, 3, Y[2])

    # Left and right walnut frame borders around the sloped felt surface
    for y in range(4, 11):
        xL = 3 if y < 6 else 2
        xR = 28 if y < 6 else 29
        put(img, xL + 1, y, W[5] if y < 8 else W[4])  # left rim lit
        put(img, xR - 1, y, W[2])                      # right rim shaded
        if xR == 29:
            put(img, 29, y, W[0])  # outer dark wood edge showing wedge thickness

    # Sloped green felt writing surface (y=4..10, spanning across the two unfolded wedge halves)
    # Upper wedge half: y=4..6; central fold seam: y=7; lower wedge half: y=8..10
    for y in range(4, 11):
        fL = 5 if y < 6 else 4
        fR = 26 if y < 6 else 27
        for x in range(fL, fR + 1):
            # Light from top-left: brighter green toward top-left, deeper green toward bottom-right
            dist = (x - fL) * 0.4 + (y - 4) * 1.3
            if dist < 4.2:
                col = G[4]
            elif dist < 8.5:
                col = G[3]
            elif dist < 13.0:
                col = G[2]
            else:
                col = G[1]
            put(img, x, y, col)

    # Felt recessed inner border shading (wood lip casts 1px shadow at top and left of felt)
    hline(img, 5, 26, 4, G[1])
    put(img, 5, 4, G[0])
    vline(img, 5, 4, 5, G[2])
    vline(img, 4, 6, 10, G[2])
    hline(img, 4, 27, 10, G[0])  # crisp dark green outline where felt meets front walnut rail

    # Subtle felt nap texture speckles
    put(img, 8, 5, G[5])
    put(img, 10, 5, G[4])
    put(img, 7, 6, G[4])
    put(img, 19, 8, G[1])
    put(img, 23, 9, G[1])

    # Central horizontal fold seam between the two unfolded wedge halves (y=7)
    # Shows narrow walnut lip/crease and recessed brass flush hinges on left & right!
    hline(img, 4, 27, 7, G[1])
    hline(img, 3, 4, 7, W[1])    # left side notch where the two wedges hinge together
    hline(img, 27, 28, 7, W[1])  # right side notch where the two wedges hinge together
    # Two small flush brass hinges inset along the fold line (x=7..8 and x=23..24, y=7)
    put(img, 7, 7, Y[4])
    put(img, 8, 7, Y[2])
    put(img, 23, 7, Y[3])
    put(img, 24, 7, Y[1])
    # Subtle highlight right below seam on lower half felt catching top-left light
    hline(img, 6, 18, 8, G[3])
    hline(img, 6, 11, 8, G[4])

    # Brass corner ribbons / brackets on the walnut frame corners
    # Top-left & top-right corners
    put(img, 4, 1, Y[1])
    put(img, 4, 2, Y[4])
    put(img, 27, 1, Y[0])
    put(img, 27, 2, Y[3])
    # Mid-hinge brass side plates on outer walnut edge
    put(img, 2, 7, Y[3])
    put(img, 29, 7, Y[1])

    # Front walnut face detail (y=11..13): top bevel highlight at y=11, front panel grain at y=12, brass escutcheon plate
    hline(img, 3, 28, 11, W[5])
    hline(img, 18, 28, 11, W[4])
    # Wood grain along front face y=12
    for x in range(3, 29):
        col = W[3] if x < 16 else W[2]
        if x in (6, 7, 11, 20):
            col = W[4] if x < 16 else W[3]
        if x in (24, 25, 27, 28):
            col = W[1]
        put(img, x, 12, col)

    # Front-left corner & front-right corner brass bindings
    put(img, 3, 11, Y[4])
    put(img, 3, 12, Y[3])
    put(img, 28, 11, Y[3])
    put(img, 28, 12, Y[1])

    # Center brass keyhole / latch plate on front wedge face (x=14..17, y=11..12)
    put(img, 14, 11, Y[4])
    put(img, 15, 11, Y[5])
    put(img, 16, 11, Y[3])
    put(img, 17, 11, Y[2])
    put(img, 14, 12, Y[3])
    put(img, 15, 12, Y[0])  # keyhole slot
    put(img, 16, 12, Y[2])
    put(img, 17, 12, Y[1])

    return img


def draw_brass_bound_folio():
    """
    32x32 px. Oversized burgundy choir book lying closed on the floor,
    3/4 top-down view: large burgundy leather front/top cover clearly visible,
    thick spine on the left with raised ribs & brass bosses, pale cream page block
    visible along the front (bottom) and fore-edge (right), square brass corner caps,
    center brass boss/medallion, and two heavy brass clasps projecting beyond the pale page block.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    B = PAL["maple"]      # rich deep burgundy leather: [#2c1024 .. #d07850]
    BR = PAL["brick"]     # subtle warm leather highlights/texture
    Y = PAL["yellow"]     # brass hardware: [#4a3020, #7a5420, #aa8024, #d4ac38, #ecd060, #f8eca0]
    K = PAL["cream"]      # pale parchment page block: [#5e4f5c .. #faf3dc]
    S = PAL["ink"]        # contact shadow

    # Contact shadow under bottom & right of heavy folio (including under projecting clasps)
    rect(img, 3, 28, 27, 29, S[0])
    hline(img, 4, 26, 30, S[1])
    vline(img, 27, 7, 28, S[0])
    vline(img, 28, 9, 27, S[1])
    # Shadow under the two projecting fore-edge clasps on the right (around y=11..14 and y=19..22, x=28..30)
    rect(img, 27, 12, 30, 14, S[0])
    rect(img, 27, 20, 30, 22, S[0])
    put(img, 30, 15, S[1])
    put(img, 30, 23, S[1])

    # Lower board edge peeking underneath page block at bottom & right (y=27..28, x=2..26)
    hline(img, 3, 26, 27, B[1])
    hline(img, 3, 26, 28, B[0])
    # Lower board brass corner peek at bottom-right (x=24..26, y=27..28)
    hline(img, 24, 26, 27, Y[1])
    hline(img, 24, 26, 28, Y[0])

    # Right fore-edge pale page block (visible thickness on right side under top cover overhang, x=24..26, y=5..26)
    # In 3/4 view with slight side visibility or recessed fore-edge thickness:
    for y in range(5, 27):
        put(img, 25, y, K[3] if y % 2 == 0 else K[2])
        put(img, 26, y, K[0])  # crisp cream[0] outer outline of page block

    # Front (bottom-facing) pale page block thickness! (y=21..26, x=4..25) -> 6px tall thick choir folio block
    for y in range(21, 27):
        for x in range(5, 26):
            if y == 21:
                # Shadow cast directly underneath the overhanging burgundy top cover
                col = K[2] if x < 18 else K[1]
            elif y == 26:
                # Bottom outline / dark edge of page block resting on lower board
                col = K[1]
            else:
                # Layered parchment striations
                stripe = (y + (1 if x % 5 == 0 else 0)) % 2
                if x < 14:
                    col = K[5] if stripe == 0 else K[4]
                elif x < 21:
                    col = K[4] if stripe == 0 else K[3]
                else:
                    col = K[3] if stripe == 0 else K[2]
            put(img, x, y, col)
    # Page block outlines where exposed
    vline(img, 26, 21, 26, K[0])

    # Heavy spine on the left side (x=2..5, y=2..28): rounded vertical leather spine with raised ribs
    for y in range(2, 28):
        put(img, 2, y, B[0])  # left spine outline
        if y == 2 or y == 27:
            hline(img, 2, 5, y, B[0])
        elif y < 20:
            # Top plane of rounded spine
            put(img, 3, y, B[4])
            put(img, 4, y, B[3])
            put(img, 5, y, B[1])  # spine groove crease
        else:
            # Front drop of rounded spine curving down over front thickness
            put(img, 3, y, B[2])
            put(img, 4, y, B[1])
            put(img, 5, y, B[0])

    # Raised spine bands/ribs across spine (at y=5, 10, 15, 20, 24)
    for ry in (5, 10, 15, 20, 24):
        put(img, 2, ry, B[0])
        put(img, 3, ry - 1, B[4] if ry < 21 else B[3])
        put(img, 4, ry - 1, B[4] if ry < 21 else B[2])
        put(img, 3, ry, B[5] if ry < 21 else B[3])
        put(img, 4, ry, B[3] if ry < 21 else B[2])
        put(img, 5, ry, B[2] if ry < 21 else B[1])

    # Top burgundy leather cover plane (x=5..26, y=2..20 -> 19px tall top plane, above 8px front block = ~70/30 or let's make top plane y=2..19 (18px) and front y=20..28 (9px), ~66% top / 34% front, or rule 1 says top plane ~25-45% or clearly visible! Wait: re-read Rule 1 carefully!)
    # Rule 1: "the top plane is clearly visible (about 25-45% of the object's height) above a front face that shows depth and material detail."
    # WAIT A SECOND! Look at Rule 1:
    # "the top plane is clearly visible (about 25-45% of the object's height) above a front face that shows depth and material detail."
    # Let's check a flat book lying on the floor vs top plane ratio:
    # For a thick oversized choir book (32x32), if it lies closed on the floor, how tall is the object on the 32x32 canvas?
    # Wait: if the folio spans y=4..27 (height 24px):
    # If the top cover is foreshortened in 3/4 view: e.g., top plane y=4..16 (13px, ~52%) or y=5..16 (12px, 46%) and front face (cover lip + thick pale page block + heavy clasps + bottom board) is y=17..26 (10px)!
    # Let's check: 11px top plane + 11px front/thickness? Wait - a choir book isn't a cube, if front thickness is 12px it might look like a chest, OR wait: a massive medieval choir antiphoner / gradual IS super thick (wooden boards + thick vellum block, ~6-8px front face, ~13-14px foreshortened top cover, total height ~21-22px, width 28-30px)!
    # Let's check the proportions! Width = 29px (x=1..29), Height = 23px (y=5..27):
    # Top cover plane: y=5..16 (12px tall -> 12/23 = 52%, or y=6..16 = 11px -> 47.8%, or y=6..15 = 10px -> 43.5%!).
    # Wait: let's test how 11px top plane + 9px front face looks vs 14px top plane + 8px front face!
    # If top plane is y=5..16 (12px) and front face is y=17..26 (10px: 2px upper wooden/leather board edge + 6px thick vellum page block + 2px lower wooden/leather board edge = 10px), total height = 22px (y=5..26), top plane is 11-12px (~48-50%), width is 29px (x=1..29)! Wait: does 32x32 want "Fill most of the canvas; keep a transparent margin only where the shape needs it"?
    # Look at Rule 3: "Fill most of the canvas; keep a transparent margin only where the shape needs it."
    # If canvas is 32x32, to fill most of a 32x32 canvas while obeying 3/4 top-down perspective:
    # Suppose the choir book lies angled/oriented horizontally or portrait on the 32x32 floor:
    # Total object height y=3..29 (27px), width x=2..30 (29px).
    # Top cover plane: y=3..18 (16px) and front thickness + projecting clasps: y=19..29 (11px)!
    # Wait: 16 / 27 = 59% top, 41% front, OR top plane y=3..16 (14px = 50%) and front face y=17..28 (12px)!
    # Wait: if a book has a 12px front face out of 26px height, does it still read unmistakably as a closed choir book and NOT a box/chest?
    # Let's think carefully! Why does a book read as a book vs a box?
    # 1. Spine on the left (rounded ridge with raised bands), while front AND right sides show recessed pale cream page block sandwiched between overhanging upper and lower burgundy boards! A chest has solid wood walls all around; a book has overhanging leather boards (2px thick) sandwiching a recessed pale striated vellum page block, with heavy brass straps/clasps clamping from the top board down across the page block onto the lower board (and projecting out beyond the page block!).
    # 2. What if the clasps project BOTH out to the right fore-edge OR out past the front page block?
    # Re-read the prompt description carefully!
    # `id "fa-library-brass-bound-folio": exactly 32x32 px. An oversized burgundy choir book lies closed on the floor, with square brass corner caps and two heavy clasps projecting beyond its pale page block..`
    # Look at the phrasing:
    # "with square brass corner caps and two heavy clasps projecting beyond its pale page block.."
    # Think about how a book is oriented when its two clasps are on the fore-edge!
    # Case A: Spine is at the BACK (top edge, y=3..6), so the pale page block faces FORWARD toward the viewer (front face, y=18..26) AND on the left/right ends, OR spine is on the LEFT (x=2..6) so the fore-edge with the two clasps is on the RIGHT (projecting right beyond the pale page block at x=26..30), OR spine is at the TOP-BACK so the two heavy clasps are on the FRONT face projecting forward/downward beyond the pale page block!
    # Let's compare Spine-on-Left vs Spine-at-Back:
    # Wait: if Spine is on the Left:
    # - Top cover has 4 corners: top-left & bottom-left are spine corners (books historically have square brass corner caps on the outer fore-edge corners AND/OR all 4 corners!). And on the right fore-edge, two heavy clasps project right beyond the pale page block (x=25..29), while the bottom edge ALSO shows the pale page block!
    # - What if Spine is at the BACK (top, y=3..6)?
    #   - Top cover spans x=3..28, y=4..18. All 4 square brass corner caps (or front 2 + back 2) sit cleanly on the 4 corners of the cover!
    #   - Front face (y=19..26) is the FORE-EDGE of the oversized choir book! You see the entire pale cream page block across the front (x=4..27, y=20..25), sandwiched between the top burgundy board (y=18..19) and bottom burgundy board (y=26..27), AND the TWO HEAVY BRASS CLASPS come over the front edge of the top cover, drop down across the pale page block, and PROJECT forward/downward (y=18..29) beyond the pale page block!
    #   - WAIT A MINUTE! Compare both!
    #   - In Spine-on-Left: the spine is super recognizable as a book (vertical spine on left, pages on bottom and right, clasps projecting to the right beyond the pale right-hand page block!). AND all 4 corners of the burgundy cover have square brass corner caps (medieval choir antiphoners / cathedral books famously had 4 square brass corner plates—one at every corner of the rectangular board—plus a central quinto/boss!).
    #   - Wait: in Spine-on-Left, look at the right side: the pale page block is visible on BOTH the front (bottom edge of book) AND the right (fore-edge of book)! And the two heavy brass clasps extend from the right edge of the top cover, wrap around and project 3-4 pixels to the RIGHT beyond the pale page block!
    #   - Let's also check: in Spine-at-Back, does a horizontal slab with pages on front look like a book or could it look like a mattress/altar/step? Without a visible left spine, a rectangle with white front stripes can look like an altar or podium! With Spine-on-Left, the rounded ribbed left spine + 4 square brass corner plates + central brass boss + white striated page block along BOTH the front face and right fore-edge + 2 chunky brass clasps projecting right beyond the fore-edge page block reads 1000% INSTANTLY as an oversized medieval choir book at 1x!
    # Let's double check the top-plane to front-face ratio for Spine-on-Left!
    # If total book height is y=4..28 (25px):
    # - Top cover plane: y=4..18 (15px, or y=4..17 = 14px)
    # - Front face (upper board front edge y=18..19 + pale page block y=20..25 + lower board front edge y=26..27): 10px!
    # Look at that ratio: 14px top plane, 10px front face -> top plane is 14/24 = 58% (or 12px top plane y=5..16 + 10px front face y=17..26 -> 12/22 = 54%, or 11px top + 11px front = 50%, or y=4..15 = 12px top + y=16..27 = 12px front).
    # Wait: would 12px front thickness make a book look too boxy (like a treasure chest) or just right?
    # Let's visualize 32x32 pixel art RPG books (like Chrono Trigger / FF6 / Sea of Stars / Octopath):
    # An oversized floor choir folio on a 32x32 tile:
    # Width: x=1..30 (30px wide!).
    # Height: y=4..28 (25px tall!).
    # Top cover plane: y=4..17 (14px tall) -> big enough to clearly show:
    #   - 4 square brass corner caps (each 4x4 px!) at the 4 corners of the top cover
    #   - Too-small top plane (e.g. 6px) wouldn't even fit two 4x4 corner caps vertically! With 14px tall top plane (y=4..17):
    #     - Top corner caps occupy y=4..7 (4px)
    #     - Bottom corner caps of top cover occupy y=14..17 (4px)
    #     - Between them (y=8..13, 6px) sits the burgundy leather panel with gold/brass central choir medallion (4x4 at y=9..12) and blind-tooled leather border!
    #   - Front face below top cover: y=18..27 (10px tall!):
    #     - y=18: front vertical thickness of the heavy top wooden/leather cover board (with brass corner cap lips wrapping down onto y=18!)
    #     - y=19..24 (6px tall!): thick pale cream vellum page block with horizontal page striations, slightly recessed 1px inward from the cover board overhang, with ribbon bookmark tail peeking out!
    #     - y=25..26 (2px tall): front vertical thickness of the heavy bottom burgundy cover board (with lower brass corner caps visible at the corners!)
    #     - y=27..28: soft dark contact shadow on the floor!
    # Let's check the proportions of that:
    # Width = 30px (x=1..30), Height = 24px (y=4..27) + 2px shadow (y=28..29) = 26px total height!
    # Top plane height = 14px (y=4..17), Front face height = 9px (y=18..26). 14 / 23 is clean, substantial 3/4 top-down (top plane ~45-55%, front face ~40-45%, full material detail on front AND right fore-edge!).
    # Wait: let's check the right fore-edge where the two heavy clasps project beyond the pale page block!
    # Let's trace x coordinates carefully so the right fore-edge page block AND the two projecting heavy clasps are crystal clear:
    # - Spine on left: x=1..5
    # - Top cover board spans x=5..25 (so total cover width including spine is x=1..25, 25px wide)
    # - Right fore-edge pale page block is visible under the right edge of the top cover! Wait: in strict 3/4 top-down (orthographic top-front, not isometric!), you look from front-above. Why would you see the right fore-edge if it's purely front-above?
    #   1) Even in strict 3/4 top-down, the top cover board ends at x=25, and if the clasps attach on the right edge (x=24..25), they project out to the RIGHT (x=26..30) beyond the page block (which sits at x=24..25, recessed slightly, or flares 1px at x=25..26)!
    #   2) WAIT: What if the pale page block on the right is visible because the book's right side tapers slightly OR because the clasps project beyond the pale page block on the RIGHT (x=25..30) AND/OR what if the spine is at the TOP (back) so the pale page block is across the entire FRONT (y=19..24) and the two heavy clasps project FORWARD/DOWNWARD (out to y=27..29 and slightly forward) beyond the pale page block?!
    #   HOLD ON! Think about BOTH possibilities!
    #   Let's re-read carefully:
    #   "An oversized burgundy choir book lies closed on the floor, with square brass corner caps and two heavy clasps projecting beyond its pale page block.."
    #   Look at the two ways a book lies closed on the floor in 3/4 top-down:
    #   Way 1 (Spine on Left, Fore-edge on Right):
    #     - Left (x=2..5): curved thick burgundy spine with raised bands.
    #     - Top plane (x=6..25, y=4..17): burgundy cover with 4 square brass corner caps (at top-left next to spine, top-right, bottom-left next to spine, bottom-right) and central brass boss.
    #     - Front face (x=5..25, y=18..26): bottom/tail edge of the book! Shows overhanging top cover lip (y=18), thick pale cream page block (y=19..24, x=6..25), and bottom cover board (y=25..26).
    #     - Right edge (x=25..30): the fore-edge! The pale page block reaches x=25..26 (visible along y=6..24 as a 2px pale cream column under the cover edge), and TWO HEAVY BRASS CLASPS mounted on the right edge of the cover (at y=7..9 and y=13..15) extend to x=29..30, dropping vertically down (y=7..14 and y=13..22) across the fore-edge and projecting 3-4px to the right beyond the pale page block!
    #   Way 2 (Spine at Back/Top, Fore-edge at Front/Bottom):
    #     - Back/Top edge (x=3..28, y=4..6): rounded thick burgundy spine running horizontally at the back with vertical raised spine ribs!
    #     - Top plane (x=3..28, y=6..17): burgundy cover with 4 square brass corner caps at all 4 corners and central choir emblem.
    #     - Front face (x=3..28, y=18..26): the fore-edge facing the camera! Shows top cover lip (y=18), big pale cream page block (x=4..27, y=19..24), bottom board (y=25..26), AND two heavy brass clasps (at x=9..12 and x=19..22) clamping down over the pale page block and projecting out at the bottom (y=17..28) beyond the pale page block!
    #   WAIT A SECOND! Compare Way 1 and Way 2!
    #   In Way 1 (Landscape/Portrait book with Spine on Left):
    #     - When anyone draws a book icon or RPG floor book sprite, 95% of books have the spine on the left (or bottom-left) so the reader immediately sees the C-curve of the spine on the left contrasted with the flat white page block at the bottom and right!
    #     - AND in Way 1, when clasps project to the right (x=26..29) beyond the right-side pale page block (x=25..26), the silhouette itself has two unmistakable brass clasp tabs sticking out on the right side beyond the pale pages!
    #     - Wait: in Way 2, clasps sticking down in front of the bottom board only stick 1-2px below the bottom board silhouette, whereas in Way 1, the two heavy clasps stick 3-4px out to the RIGHT in clear silhouette beyond the pale page block, AND drop down with 3D front thickness!
    #     - Even better: in Way 1, the pale page block is visible BOTH across the entire front face (x=5..26, y=19..24, 6px tall!) AND along the right fore-edge (x=25..26, y=6..24, 2px wide!), so the clasps at x=24..29 visibly project right beyond the pale page block!
    #   Let's check every detail of Way 1 to make sure there is zero ambiguity and it looks extraordinary at 1x!

    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Dimensions for Way 1:
    # Spine: x=2..5, y=4..26
    # Top cover board: x=6..25, y=4..17 (14px tall top plane)
    # Upper board front thickness: x=6..25, y=18
    # Pale page block (front tail-edge): x=6..25, y=19..24 (6px tall!)
    # Pale page block (right fore-edge): x=25..26, y=6..24 (peeking out on right side)
    # Lower board front thickness: x=5..26, y=25..26 (with right corner extending to x=26)
    # Two heavy brass clasps on right fore-edge:
    #   Upper clasp: attached on top cover at x=22..25, y=6..8, projecting right to x=26..29, wrapping down front-facing clasp body y=6..13!
    #   Lower clasp: attached on top cover at x=22..25, y=12..14, projecting right to x=26..29, wrapping down front-facing clasp body y=12..21!
    # Look how both clasps clearly project 3px beyond x=26 (the pale page block at x=25..26) out to x=29!

    # 1. Soft opaque contact shadow on floor (y=27..29, plus right clasp shadows)
    rect(img, 3, 27, 27, 28, S[0])
    hline(img, 4, 26, 29, S[1])
    put(img, 2, 27, S[1])
    put(img, 28, 27, S[1])
    # Shadow under upper & lower projecting clasps on right
    rect(img, 27, 13, 29, 14, S[0])
    put(img, 30, 13, S[1])
    rect(img, 27, 22, 29, 23, S[0])
    put(img, 30, 22, S[1])
    vline(img, 27, 15, 26, S[0])

    # 2. Lower burgundy board peeking at bottom (y=25..26) and right lower edge (x=26, y=18..26)
    rect(img, 5, 25, 26, 26, B[1])
    hline(img, 5, 26, 26, B[0])  # bottom outline of burgundy lower board
    # Lower board right-corner brass cap peek (x=23..26, y=25..26)
    rect(img, 23, 25, 26, 25, Y[2])
    hline(img, 23, 26, 26, Y[0])
    put(img, 26, 25, Y[0])

    # 3. Pale cream page block: front face (x=6..25, y=19..24) + right fore-edge (x=25..26, y=6..24)
    # Right fore-edge pages (shaded side of page block)
    for y in range(6, 25):
        put(img, 25, y, K[3] if y % 2 == 0 else K[2])
        put(img, 26, y, K[0])  # dark cream[0] outline of page block on right

    # Front page block (thick layered choir vellum leaves)
    for y in range(19, 25):
        for x in range(6, 26):
            if y == 19:
                # Cast shadow directly beneath overhanging top cover
                col = K[2] if x < 18 else K[1]
            elif y == 24:
                # Bottom crease where pages rest on lower board
                col = K[2] if x < 16 else K[1]
            else:
                # Distinct horizontal page striations + subtle vertical leaf breaks
                if y % 2 == 0:
                    col = K[6] if x < 13 else (K[5] if x < 20 else K[4])
                else:
                    col = K[4] if x < 13 else (K[3] if x < 20 else K[2])
                if x in (11, 19) and y in (21, 23):
                    col = K[3]
            put(img, x, y, col)
    vline(img, 26, 19, 24, K[0])

    # Gold/red silk choir bookmark ribbon tail hanging out of front page block (x=14..15, y=21..27)
    put(img, 14, 21, PAL["red"][2])
    put(img, 14, 22, PAL["red"][3])
    put(img, 15, 22, PAL["red"][1])
    put(img, 14, 23, PAL["red"][4])
    put(img, 15, 23, PAL["red"][2])
    put(img, 13, 24, PAL["red"][3])
    put(img, 14, 24, PAL["red"][2])
    put(img, 13, 25, PAL["red"][4])
    put(img, 14, 25, Y[4])  # gold embroidered tip
    put(img, 13, 26, Y[3])
    put(img, 14, 26, PAL["red"][0])

    # 4. Top burgundy leather cover plane (x=6..25, y=4..17) + front board thickness (y=18)
    hline(img, 6, 25, 4, B[0])   # top outline
    vline(img, 25, 4, 18, B[0])  # right outline of top cover board
    for y in range(5, 18):
        for x in range(6, 25):
            # Top-left light gradient across rich burgundy leather
            d = (x - 6) * 0.45 + (y - 5) * 0.75
            if d < 5.0:
                col = B[4]
            elif d < 10.5:
                col = B[3]
            else:
                col = B[2]
            put(img, x, y, col)

    # Recessed blind-tooled inner rectangular frame on leather cover (x=8..22, y=6..15)
    hline(img, 8, 22, 6, B[1])
    hline(img, 8, 22, 15, B[4])
    vline(img, 8, 6, 15, B[1])
    vline(img, 22, 6, 15, B[3])
    # Inner gold-tooled corner dots inside panel
    for gx, gy in ((10, 8), (20, 8), (10, 13), (20, 13)):
        put(img, gx, gy, Y[3])

    # Front vertical edge of top burgundy board (y=18, x=6..25)
    for x in range(6, 25):
        put(img, x, 18, B[1] if x < 18 else B[0])
    hline(img, 6, 20, 17, B[2])  # slight bevel before front drop

    # 5. Heavy rounded burgundy spine on the left (x=2..5, y=4..26)
    hline(img, 3, 5, 4, B[0])
    hline(img, 3, 5, 26, B[0])
    vline(img, 2, 5, 25, B[0])
    for y in range(5, 26):
        if y < 17:
            # Upper/top curve of spine catching top-left light
            put(img, 3, y, B[5] if y < 11 else B[4])
            put(img, 4, y, B[3])
            put(img, 5, y, B[1])  # hinge channel between spine and cover
        elif y < 22:
            # Front turn of spine curve (highlight crest where spine bends downward!)
            put(img, 3, y, B[3])
            put(img, 4, y, B[2])
            put(img, 5, y, B[1])
        else:
            # Lower curve of spine into shadow
            put(img, 3, y, B[2])
            put(img, 4, y, B[1])
            put(img, 5, y, B[0])

    # Raised horizontal leather spine hubs/bands (y=7, 11, 15, 19, 23)
    for ry in (7, 11, 15, 19, 23):
        put(img, 2, ry, B[0])
        if ry < 18:
            put(img, 3, ry - 1, BR[5])
            put(img, 3, ry, B[5])
            put(img, 4, ry, B[4])
            put(img, 5, ry, B[2])
        else:
            put(img, 3, ry, B[4])
            put(img, 4, ry, B[3])
            put(img, 5, ry, B[1])

    # 6. Central brass boss / choir cross medallion on cover (x=13..17, y=9..12)
    rect(img, 13, 9, 17, 12, Y[1])
    rect(img, 14, 9, 16, 12, Y[3])
    rect(img, 13, 10, 17, 11, Y[3])
    put(img, 14, 10, Y[5])  # bright top-left specular highlight on raised dome
    put(img, 15, 10, Y[4])
    put(img, 15, 11, Y[3])
    put(img, 16, 11, Y[2])

    # 7. Four Square Brass Corner Caps on the top cover (each 4x4 px, outlined properly, wrapping 1px down front edge)
    # Top-left cap (x=6..9, y=4..7)
    rect(img, 6, 4, 9, 7, Y[3])
    hline(img, 6, 9, 4, Y[0])    # top dark brass outline
    vline(img, 6, 5, 7, Y[1])    # left edge against spine channel
    hline(img, 7, 9, 5, Y[5])    # bright lit brass top
    put(img, 7, 6, Y[4])
    put(img, 8, 6, Y[2])         # rivet
    hline(img, 6, 9, 7, Y[1])    # bottom bevel of cap
    vline(img, 9, 5, 7, Y[1])

    # Top-right cap (x=22..25, y=4..7)
    rect(img, 22, 4, 25, 7, Y[3])
    hline(img, 22, 25, 4, Y[0])
    vline(img, 25, 4, 7, Y[0])
    hline(img, 22, 24, 5, Y[4])
    put(img, 22, 5, Y[5])
    put(img, 23, 6, Y[2])        # rivet
    hline(img, 22, 24, 7, Y[1])
    vline(img, 22, 5, 7, Y[1])

    # Bottom-left cap on front-left of top cover (x=6..9, y=14..18, wrapping onto front board edge y=18)
    rect(img, 6, 14, 9, 17, Y[3])
    hline(img, 6, 9, 14, Y[4])
    put(img, 7, 15, Y[5])
    put(img, 8, 16, Y[1])        # rivet
    vline(img, 6, 14, 18, Y[1])
    vline(img, 9, 14, 18, Y[1])
    hline(img, 6, 9, 17, Y[4])   # front crest highlight
    hline(img, 6, 9, 18, Y[1])   # front drop thickness of corner cap
    put(img, 7, 18, Y[2])
    # Matching bottom-left cap peek on lower board (x=6..9, y=25..26)
    hline(img, 6, 9, 25, Y[2])
    hline(img, 6, 9, 26, Y[0])

    # Bottom-right cap on front-right of top cover (x=22..25, y=14..18, wrapping onto front & right edge)
    rect(img, 22, 14, 25, 17, Y[3])
    hline(img, 22, 24, 14, Y[4])
    put(img, 23, 15, Y[4])
    put(img, 23, 16, Y[1])       # rivet
    vline(img, 22, 14, 18, Y[1])
    vline(img, 25, 14, 18, Y[0])
    hline(img, 22, 24, 17, Y[3])
    hline(img, 22, 25, 18, Y[1])
    put(img, 25, 18, Y[0])

    # 8. Two Heavy Brass Clasps projecting right beyond the pale page block (x=26)!
    # Upper heavy clasp: anchor strap on top cover (x=23..25, y=8..9), projects out to x=26..29 (4px beyond cover, 3px beyond page block x=26!),
    # wraps downward from y=8 to y=13 to latch onto lower board!
    # Anchor plate on cover:
    rect(img, 23, 8, 25, 9, Y[3])
    hline(img, 23, 25, 8, Y[4])
    put(img, 23, 8, Y[1])
    # Projecting top knuckle of upper clasp (x=26..29, y=8..9)
    hline(img, 26, 29, 7, Y[0])   # top outline of projecting heavy clasp
    hline(img, 26, 28, 8, Y[5])   # bright top plane of projecting brass clasp
    hline(img, 26, 28, 9, Y[4])
    # Vertical drop bar of upper clasp clamping outside the page block (x=27..29, y=9..12)
    vline(img, 29, 8, 12, Y[0])   # outer right dark brass outline
    vline(img, 28, 9, 12, Y[2])   # shaded right bevel
    vline(img, 27, 9, 12, Y[3])   # front face of heavy clasp
    vline(img, 26, 10, 12, Y[1])  # inner shadow against page block
    hline(img, 26, 29, 12, Y[0])  # bottom outline of upper clasp foot

    # Lower heavy clasp: anchor strap on top cover (x=23..25, y=12..13), projects out to x=26..29,
    # wraps downward across the pale page block to y=21!
    rect(img, 23, 12, 25, 13, Y[3])
    hline(img, 23, 25, 12, Y[4])
    put(img, 23, 12, Y[1])
    # Projecting top knuckle of lower clasp (x=26..29, y=12..14)
    hline(img, 26, 29, 11, Y[0])  # top outline (distinct gap at y=10..11 or let's make upper clasp end at y=11 so there's a crisp gap exposing pale pages between them!)
    # Wait: let's adjust upper clasp to y=6..10 and lower clasp to y=13..21 so pale page block is clearly visible ABOVE, BETWEEN (y=11..12), and BELOW (y=22..24) the two clasps!
    # Let's clean and redraw the two clasps with that crisp separation!

    # Restore x=23..29, y=6..23 before clean clasp placement
    # Re-ensure top-right cap (x=22..25, y=4..7) & leather (y=8..13) & bottom-right cap (y=14..18) & pages (x=25..26) are clean:
    for y in range(8, 14):
        for x in range(23, 25):
            put(img, x, y, B[2])
        put(img, 25, y, B[0])
    for y in range(7, 24):
        for x in range(27, 31):
            put(img, x, y, (0, 0, 0, 0))
    for y in range(6, 25):
        if y > 18:
            put(img, 25, y, K[3] if y % 2 == 0 else K[2])
        put(img, 26, y, K[0] if y >= 6 else (0, 0, 0, 0))
    # Restore right shadow where needed
    vline(img, 27, 11, 13, S[0])
    rect(img, 27, 21, 29, 22, S[0])
    vline(img, 27, 23, 26, S[0])

    # UPPER HEAVY CLASP (attaches at y=7..8, projects to x=29, drops to y=12):
    # Top strap on cover (x=23..25, y=8..9)
    put(img, 23, 8, Y[1])
    put(img, 24, 8, Y[5])
    put(img, 25, 8, Y[4])
    put(img, 23, 9, Y[1])
    put(img, 24, 9, Y[3])
    put(img, 25, 9, Y[2])
    # Projecting clasp body (x=26..29, y=7..12) -> projects 3px right of page block x=26!
    hline(img, 26, 29, 7, Y[0])   # top outline
    put(img, 26, 8, Y[5])         # top plane bright highlight
    put(img, 27, 8, Y[5])
    put(img, 28, 8, Y[4])
    put(img, 29, 8, Y[0])
    put(img, 26, 9, Y[3])         # front-facing bend
    put(img, 27, 9, Y[4])
    put(img, 28, 9, Y[3])
    put(img, 29, 9, Y[0])
    for cy in (10, 11):
        put(img, 26, cy, Y[1])
        put(img, 27, cy, Y[3])
        put(img, 28, cy, Y[2])
        put(img, 29, cy, Y[0])
    hline(img, 26, 29, 12, Y[0])  # bottom outline of upper clasp

    # Pale page block clearly visible BETWEEN the two clasps at x=25..26, y=13..14!
    put(img, 26, 13, K[4])
    put(img, 27, 13, K[0])
    put(img, 26, 14, K[3])
    put(img, 27, 14, K[0])
    # Also widen right fore-edge page block by 1px (x=26 pages, x=27 outline) from y=6..24 so the pale pages on the right are bright and unmistakable, and clasps project even further to x=30!
    for y in range(6, 25):
        if y <= 18:
            # Under right overhang of top cover (cover ends at x=25, pages peek at x=26, outline at x=27)
            put(img, 26, y, K[4] if y % 2 == 0 else K[3])
            put(img, 27, y, K[0])
        else:
            put(img, 25, y, K[4] if y % 2 == 0 else K[3])
            put(img, 26, y, K[3] if y % 2 == 0 else K[2])
            put(img, 27, y, K[0])
    # Extend lower board 1px to x=27 to sit under x=26..27 pages
    put(img, 27, 25, Y[1])
    put(img, 27, 26, Y[0])

    # Redraw UPPER HEAVY CLASP projecting to x=30 (3px beyond page block outline x=27!)
    hline(img, 26, 30, 7, Y[0])
    put(img, 26, 8, Y[5])
    put(img, 27, 8, Y[5])
    put(img, 28, 8, Y[4])
    put(img, 29, 8, Y[3])
    put(img, 30, 8, Y[0])
    put(img, 26, 9, Y[4])
    put(img, 27, 9, Y[4])
    put(img, 28, 9, Y[3])
    put(img, 29, 9, Y[2])
    put(img, 30, 9, Y[0])
    for cy in (10, 11):
        put(img, 27, cy, Y[1])
        put(img, 28, cy, Y[3])
        put(img, 29, cy, Y[2])
        put(img, 30, cy, Y[0])
    hline(img, 27, 30, 12, Y[0])

    # LOWER HEAVY CLASP (attaches on cover at x=23..25, y=14..15, projects right to x=30, clamps down to y=21!)
    put(img, 23, 15, Y[1])
    put(img, 24, 15, Y[5])
    put(img, 25, 15, Y[4])
    put(img, 23, 16, Y[1])
    put(img, 24, 16, Y[4])
    put(img, 25, 16, Y[3])
    hline(img, 26, 30, 14, Y[0])  # top outline of lower projecting clasp
    put(img, 26, 15, Y[5])
    put(img, 27, 15, Y[5])
    put(img, 28, 15, Y[4])
    put(img, 29, 15, Y[3])
    put(img, 30, 15, Y[0])
    put(img, 26, 16, Y[4])
    put(img, 27, 16, Y[4])
    put(img, 28, 16, Y[3])
    put(img, 29, 16, Y[2])
    put(img, 30, 16, Y[0])
    for cy in range(17, 21):
        put(img, 27, cy, Y[1])
        put(img, 28, cy, Y[3] if cy != 19 else Y[4])  # embossed clasp catch ridge at y=19
        put(img, 29, cy, Y[2])
        put(img, 30, cy, Y[0])
    hline(img, 27, 30, 21, Y[0])  # bottom outline of lower clasp
    # Contact shadow below lower clasp
    hline(img, 28, 30, 22, S[0])
    hline(img, 28, 29, 23, S[1])

    return img


def draw_tree_shelf():
    """
    32x48 px. A dark wooden trunk branches into alternating diagonal shelves,
    with a short row of cream and russet books nestled in each fork.
    3/4 top-down view:
    - Plinth/root base on floor at y=40..46 showing clear top plane (y=40..43) + front vertical face (y=44..45) + floor shadow.
    - Central darkwood trunk rising vertically (x=13..18) with bark grain, top beveled/planar crown at y=2..5.
    - 4 alternating diagonal branch-shelves jutting left and right from the trunk, each showing a 3/4 top plank thickness + front edge, cradling a short row of upright/tilted cream and russet books nestled right into the V-fork between trunk and diagonal shelf!
      - Top-left fork (around y=7..16)
      - Upper-right fork (around y=13..22)
      - Mid-left fork (around y=21..30)
      - Lower-right fork (around y=27..36)
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    DW = PAL["darkwood"]   # [#140c14, #22141c, #331e22, #462a28, #5c3a30, #744e3c]
    W = PAL["wood"]        # extra warm highlight if needed: W[5]=#9b6f44
    K = PAL["cream"]       # cream books: [#5e4f5c, #857466, #ab9a78, #cdbd92, #e4d6a8, #f2e8c4, #faf3dc]
    RU = PAL["brick"]      # russet books: [#2e1830, #4a2236, #6b2c2b, #893437, #a8503e, #c47452, #dc9c74]
    RO = PAL["rooftile"]   # warm russet-amber accents
    Y = PAL["yellow"]      # tiny gold spine bands on books
    S = PAL["ink"]         # floor contact shadow

    # 1. Floor contact shadow (y=44..47)
    rect(img, 5, 45, 26, 46, S[0])
    hline(img, 7, 25, 47, S[1])
    hline(img, 6, 26, 44, S[0])
    put(img, 4, 45, S[1])
    put(img, 27, 45, S[1])

    # 2. Sturdy octagonal/rectangular darkwood base plinth in 3/4 top-down (x=5..26, y=39..45)
    # Top plane of base: y=39..42 (4px deep top surface!)
    hline(img, 7, 24, 39, DW[0])
    hline(img, 6, 25, 40, DW[4])
    put(img, 6, 40, DW[0])
    put(img, 25, 40, DW[0])
    hline(img, 7, 17, 40, DW[5])  # top-left light on base top plane
    hline(img, 5, 26, 41, DW[4])
    put(img, 5, 41, DW[0])
    put(img, 26, 41, DW[0])
    hline(img, 18, 25, 41, DW[3])
    hline(img, 5, 26, 42, DW[5])  # front bevel crest of base top plane
    hline(img, 19, 25, 42, DW[4])
    put(img, 5, 42, DW[0])
    put(img, 26, 42, DW[0])

    # Front vertical face of base: y=43..45 (3px front depth)
    for y in (43, 44):
        for x in range(5, 27):
            if x == 5 or x == 26:
                col = DW[0]
            elif x < 15:
                col = DW[3] if y == 43 else DW[2]
            elif x < 21:
                col = DW[2] if y == 43 else DW[1]
            else:
                col = DW[1]
            put(img, x, y, col)
    hline(img, 5, 26, 45, DW[0])

    # Flared root buttresses connecting trunk (x=13..18) down onto base top plane (y=37..41)
    for dy, (xL, xR) in enumerate(((12, 19), (11, 20), (10, 21), (9, 22))):
        yy = 38 + dy
        put(img, xL, yy, DW[0])
        put(img, xL + 1, yy, DW[4])
        put(img, xR - 1, yy, DW[1])
        put(img, xR, yy, DW[0])

    # 3. Helper to draw a short row of books nestled upright/slightly leaned inside a branch fork
    # Before or interleaved with branches so books sit cleanly ON the diagonal shelf and AGAINST the trunk!
    def draw_book(bx, by_top, bh, bw, style="russet", lean=0):
        """
        Draws a single miniature RPG book in 3/4 top-down view:
        - Top edge (2px deep top plane showing pale cream pages framed by cover boards!)
        - Front spine face (bh px tall, bw px wide) with raised spine bands / gold dot and 3D shading.
        """
        ramp = RU if style == "russet" else (K if style == "cream" else RO)
        out_c = ramp[0]
        # Top plane of upright book (2px tall: y = by_top .. by_top+1) showing book thickness in 3/4 view!
        # Back cover line at by_top, page block slit at by_top+1
        hline(img, bx, bx + bw - 1, by_top, out_c)
        for dx in range(bw):
            # Top plane of book: left/right cover edges + pale page top
            if dx == 0:
                put(img, bx + dx, by_top + 1, ramp[4] if style != "cream" else K[5])
            elif dx == bw - 1:
                put(img, bx + dx, by_top + 1, out_c)
            else:
                put(img, bx + dx, by_top + 1, K[6] if style != "cream" else K[6])

        # Front vertical spine of upright book (by_top+2 .. by_top+bh-1)
        for dy in range(2, bh):
            yy = by_top + dy
            sx = bx + (lean if dy > bh // 2 else 0)
            for dx in range(bw):
                xx = sx + dx
                if dy == bh - 1:
                    col = out_c
                elif dx == 0:
                    # Lit left spine edge (or dark separator if adjacent)
                    col = ramp[5] if style != "cream" else K[5]
                elif dx == bw - 1:
                    # Shaded right spine edge
                    col = ramp[1] if style != "cream" else K[1]
                else:
                    col = ramp[4] if dy < 4 else ramp[3]
                    if style == "cream":
                        col = K[5] if dy < 4 else K[4]
                # Decorative horizontal spine band near top & bottom of spine
                if dy in (3, bh - 3) and 0 < dx < bw - 1:
                    col = Y[4] if style == "russet" else (RU[4] if style == "cream" else K[5])
                put(img, xx, yy, col)

    # 4. Central vertical darkwood trunk (x=13..18, y=3..41)
    # Top crown of trunk in 3/4 view (flat cut/beveled darkwood top plane at y=2..4!)
    hline(img, 14, 17, 2, DW[0])
    hline(img, 13, 18, 3, DW[5])  # lit top surface of trunk post
    put(img, 13, 3, DW[0])
    put(img, 18, 3, DW[0])
    hline(img, 13, 18, 4, DW[4])  # front bevel of trunk top plane
    put(img, 13, 4, DW[0])
    put(img, 17, 4, DW[3])
    put(img, 18, 4, DW[0])

    # Trunk body vertical bark texture (y=5..41)
    for y in range(5, 42):
        put(img, 13, y, DW[0])
        put(img, 14, y, DW[5] if y % 7 != 0 else DW[4])   # lit left bark ridge
        put(img, 15, y, DW[4] if (y + 2) % 5 != 0 else DW[3])
        put(img, 16, y, DW[3] if y % 4 != 0 else DW[2])   # central bark groove
        put(img, 17, y, DW[2] if (y + 1) % 6 != 0 else DW[1])
        put(img, 18, y, DW[0])

    # Let's design the 4 alternating diagonal branch-shelves and their nestled book rows!
    # Notice how a diagonal tree-shelf works:
    # Each diagonal branch grows outward AND upward at ~35-45 degrees from the trunk, creating a V-cradle (fork)
    # between the vertical trunk and the upward-sloping diagonal shelf plank!
    # Even better: in 3/4 top-down view, each diagonal shelf has:
    #   - A visible 2px lighter TOP plank plane (catching top-left light!)
    #   - A 2-3px darker FRONT plank thickness face below it
    #   - Darkwood[0] outline on its outer/bottom boundary
    # And nestled inside each fork (sitting directly on the sloping top plane of the branch and leaning/resting against the trunk!)
    # is a short row of 3-4 cream and russet books!

    def draw_left_branch_and_books(y_fork):
        """
        Left branch attaches to trunk (x=13) at y_fork, rises diagonally up-left to x=2 at y_fork - 6.
        Books sit nestled in the V-fork on top of the diagonal shelf (x=4..12) right against x=13 trunk!
        """
        # First draw the short row of 3 books nestled in the fork (from left to right: x=4..6, x=7..9, x=10..12)
        # Their bottoms step down along the diagonal slope toward the trunk fork!
        # Book 1 (outermost left in fork, x=4..6): russet
        draw_book(4, y_fork - 10, 7, 3, style="russet")
        # Book 2 (middle, x=7..9): cream (slightly taller!)
        draw_book(7, y_fork - 10, 9, 3, style="cream")
        # Book 3 (innermost against trunk, x=10..12): warm russet/rooftile
        draw_book(10, y_fork - 8, 8, 3, style="rooftile")
        # Dark outline separator between book 1 left side and air
        vline(img, 3, y_fork - 9, y_fork - 4, RU[0])

        # Now draw the diagonal wooden branch shelf in front/underneath their bases so they sit cleanly nestled in the fork!
        # Slope: from x=2 (y_top = y_fork - 5) down-right to x=13 (y_top = y_fork)
        for x in range(2, 14):
            # Linear slope: at x=2 -> y_fork - 5; at x=13 -> y_fork
            yt = y_fork - 5 + (x - 2) * 5 // 11
            # Top plane of diagonal shelf plank (2px tall: yt, yt+1)
            if x == 2:
                put(img, x, yt, DW[0])
                put(img, x, yt + 1, DW[0])
                put(img, x, yt + 2, DW[0])
            else:
                put(img, x, yt, DW[5])          # bright top-left lit plank surface
                put(img, x, yt + 1, DW[4])      # front-top bevel of diagonal plank
                put(img, x, yt + 2, DW[3])      # front vertical face of plank
                put(img, x, yt + 3, DW[2] if x < 10 else DW[1])  # lower front thickness
                put(img, x, yt + 4, DW[0])      # bottom darkwood outline
        # Tip outline & top outline at far left tip (x=2..4) where no books cover the shelf top
        put(img, 2, y_fork - 5, DW[0])
        put(img, 3, y_fork - 6, DW[0])
        # Under-branch gusset brace joining smoothly into trunk (x=11..13, y_fork+3..y_fork+6)
        put(img, 11, y_fork + 4, DW[1])
        put(img, 11, y_fork + 5, DW[0])
        put(img, 12, y_fork + 4, DW[2])
        put(img, 12, y_fork + 5, DW[1])
        put(img, 12, y_fork + 6, DW[0])
        # Cast shadow from branch onto left edge of trunk
        put(img, 14, y_fork + 1, DW[3])
        put(img, 14, y_fork + 2, DW[2])

    def draw_right_branch_and_books(y_fork):
        """
        Right branch attaches to trunk (x=18) at y_fork, rises diagonally up-right to x=29 at y_fork - 5.
        Books sit nestled in the V-fork on top of the diagonal shelf (x=19..27) right against x=18 trunk!
        """
        # Draw 3 nestled books from trunk outward (x=19..21, x=22..24, x=25..27)
        # Book 1 (innermost against trunk, x=19..21): cream
        draw_book(19, y_fork - 9, 9, 3, style="cream")
        # Book 2 (middle, x=22..24): russet
        draw_book(22, y_fork - 9, 8, 3, style="russet")
        # Book 3 (outermost right, x=25..27): cream or russet
        st3 = "cream" if y_fork < 26 else "rooftile"
        draw_book(25, y_fork - 9, 6, 3, style=st3)
        vline(img, 28, y_fork - 8, y_fork - 4, K[0] if st3 == "cream" else RO[0])

        # Draw diagonal right shelf plank underneath/cradling the books
        # Slope: from x=18 (y_top = y_fork) up-right to x=29 (y_top = y_fork - 5)
        for x in range(18, 30):
            yt = y_fork - (x - 18) * 5 // 11
            if x == 29:
                put(img, x, yt, DW[0])
                put(img, x, yt + 1, DW[0])
                put(img, x, yt + 2, DW[0])
                put(img, x, yt + 3, DW[0])
            else:
                put(img, x, yt, DW[4])          # top plane of right branch (slightly less bright than left due to top-left light)
                put(img, x, yt + 1, DW[3])      # front bevel
                put(img, x, yt + 2, DW[2])      # shaded front face
                put(img, x, yt + 3, DW[1])      # deep shaded underside
                put(img, x, yt + 4, DW[0])      # bottom darkwood outline
        put(img, 28, y_fork - 6, DW[0])
        put(img, 29, y_fork - 5, DW[0])
        # Under-branch gusset brace joining trunk (x=19..20, y_fork+4..y_fork+6)
        put(img, 19, y_fork + 4, DW[1])
        put(img, 19, y_fork + 5, DW[1])
        put(img, 19, y_fork + 6, DW[0])
        put(img, 20, y_fork + 4, DW[1])
        put(img, 20, y_fork + 5, DW[0])
        # Trunk overlap shadow on right side of trunk below fork
        put(img, 17, y_fork + 1, DW[1])
        put(img, 17, y_fork + 2, DW[1])

    # Place 4 alternating diagonal branch-shelves up the trunk:
    # 1. Top-left fork at y_fork = 14 (books reach y=4..14, branch tip x=2 at y=9)
    draw_left_branch_and_books(14)
    # 2. Upper-right fork at y_fork = 20 (books reach y=11..20, branch tip x=29 at y=15)
    draw_right_branch_and_books(20)
    # 3. Mid-left fork at y_fork = 28 (books reach y=18..28, branch tip x=2 at y=23)
    draw_left_branch_and_books(28)
    # 4. Lower-right fork at y_fork = 34 (books reach y=25..34, branch tip x=29 at y=29)
    draw_right_branch_and_books(34)

    # Small top-right secondary twig stub near crown (x=19..22, y=6..8) for organic tree-shelf silhouette balance
    put(img, 19, 6, DW[0])
    put(img, 20, 5, DW[0])
    put(img, 21, 5, DW[0])
    put(img, 19, 7, DW[4])
    put(img, 20, 6, DW[4])
    put(img, 21, 6, DW[3])
    put(img, 22, 6, DW[0])
    put(img, 19, 8, DW[2])
    put(img, 20, 7, DW[2])
    put(img, 21, 7, DW[0])
    put(img, 19, 9, DW[0])
    put(img, 20, 8, DW[0])

    # Add a wood knot detail on central trunk around y=23..24
    put(img, 15, 23, DW[2])
    put(img, 16, 23, DW[1])
    put(img, 15, 24, DW[1])
    put(img, 16, 24, DW[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-library-lap-desk-case": ((32, 16), draw_lap_desk_case()),
        "fa-library-brass-bound-folio": ((32, 32), draw_brass_bound_folio()),
        "fa-library-tree-shelf": ((32, 48), draw_tree_shelf()),
    }

    for sprite_id, (expected_size, img) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id} mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id} size must be {expected_size}, got {img.size}")
        verify_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()