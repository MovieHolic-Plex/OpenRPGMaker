import os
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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


PAL = {name: [hex_to_rgba(c) for c in colors] for name, colors in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for shades in PAL.values() for (r, g, b, _) in shades}


def stamp_layer(draw, x0, y0, rows, legend, expected_width):
    for dy, row in enumerate(rows):
        if len(row) != expected_width:
            raise ValueError(f"Row {dy} width {len(row)} != expected {expected_width}: {row!r}")
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in legend:
                raise KeyError(f"Unknown symbol {ch!r} at ({dx}, {dy})")
            draw.point((x0 + dx, y0 + dy), fill=legend[ch])


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def draw_blanket_pannier():
    """
    fa-lodge-trail-blanket-pannier (32x32):
    Single-pouch leather saddle pannier in strict 3/4 top-down view with visible
    top leather lid plane, right pleated depth gusset, ONE central flap strap and
    ONE centered brass buckle, plus a rolled green plaid blanket strapped across
    the top showing its spiral roll end on the right.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    legend = {
        # Opaque contact shadow
        "s": PAL["pavement"][0],
        "S": PAL["asphalt"][0],
        # Warm saddle leather pouch, lid, flap & right gusset
        "w": PAL["wood"][0],
        "1": PAL["wood"][1],
        "2": PAL["wood"][2],
        "3": PAL["wood"][3],
        "4": PAL["wood"][4],
        "5": PAL["wood"][5],
        "6": PAL["wood"][6],
        # Dark harness leather straps (2 plain top cinch bands + 1 central buckle strap)
        "d": PAL["darkwood"][0],
        "D": PAL["darkwood"][2],
        "L": PAL["darkwood"][3],
        "H": PAL["darkwood"][4],
        "T": PAL["darkwood"][5],
        # Single central brass buckle & side trail D-ring
        "b": PAL["yellow"][0],
        "B": PAL["yellow"][2],
        "Y": PAL["yellow"][3],
        "G": PAL["yellow"][4],
        "Z": PAL["yellow"][5],
        # Rolled green tartan plaid blanket & spiral end
        "g": PAL["green"][0],
        "m": PAL["green"][1],
        "n": PAL["green"][2],
        "p": PAL["green"][3],
        "q": PAL["green"][4],
        "r": PAL["green"][5],
        "f": PAL["foliage"][1],
        "F": PAL["foliage"][2],
        "c": PAL["straw"][3],
        "C": PAL["straw"][4],
    }

    rows = [
        "................................",  # 00
        "................................",  # 01
        ".....ggddgggggggggddgggggg......",  # 02: top contour of blanket roll & cinch straps
        "....gqrTHqqFqqrqqFTHqqpggggg....",  # 03: bright 3/4 top plane of green plaid roll
        "...gqcCHLcqcFqcCqcHLcqgqCqqpg...",  # 04: straw-green tartan stripe + spiral r0
        "...gqqrHLqqFqqrqqFHLpgqgggggpg..",  # 05: plaid bands + spiral r1
        "...gpprLDppFpprppFLDngqgCqqqpg..",  # 06: curving cylinder plaid + spiral r2
        "...gFFpLDFFfFFpFFfLDfgqgqggqpg..",  # 07: deep forest tartan band + spiral r3
        "...gnncLDnnfnncnnfLDmgpgqqgqpg..",  # 08: lower straw plaid check + spiral r4
        "...gmmnDDmmfmmnmmfDDmgpggggnng..",  # 09: shaded roll underside + spiral r5
        "....gmmddmmmmmmmmmddmggnnnmmg...",  # 10: bottom tuck of blanket + spiral r6
        "....wggLDgggggggggLDgg4ggggg....",  # 11: blanket resting on saddlebag top lid
        "....w66dd665THH555dd554w433w....",  # 12: lit 3/4 top leather lid plane & central strap start
        "....w6665555HLL55555443w332w....",  # 13: leather top plane curving forward + gusset top
        "..bGw5655544HLD44444343w3232w...",  # 14: left brass D-ring + upper flap + pleated right gusset
        "..GYw5544444LLD44444433w3232w...",  # 15: front leather flap + central vertical strap
        "..bBw5644444LLD44444343w3232w...",  # 16: stitched flap border + central strap
        "....w5444443LLD44443332w3232w...",  # 17: mid-lower flap above single centered buckle
        "....w564443ZGGYb4443432w3232w...",  # 18: SINGLE centered brass buckle top bar (x=11..15)
        "....w454443GdLdB3333322w2132w...",  # 19: buckle upper frame around central leather strap
        "....w235543GdZdB3343321w2132w...",  # 20: buckle central brass prong pin + rounded flap corners
        "....w1wwwwwYLLLBwwwwww1w2131w...",  # 21: crisp overhanging flap rim + strap exiting buckle
        "....w211111bYYYb1111112w2121w...",  # 22: deep cast shadow under flap + buckle bottom bar
        "....w4444432LLD23443332w2121w...",  # 23: lower pouch front + darkwood strap tongue
        "....w4544443dLd23433322w212ww...",  # 24: lower leather stitch + tapered tongue + 3/4 gusset step
        "....w44444333d233333322w21wws...",  # 25: strap pointed tip + gusset stepping forward
        "....w354444333333332322w2wwSs...",  # 26: lower pouch seam stitching + floor shadow on right
        "...sw233333322222222221wwSSss...",  # 27: rounded bottom leather bevel + gusset foot
        "...sSwwwwwwwwwwwwwwwwwwSSSss....",  # 28: bottom outline of leather pouch + contact shadow
        "...ssSSSSSSSSSSSSSSSSSSSsss.....",  # 29: opaque contact shadow core beneath pannier
        ".....sssssssssssssssssss........",  # 30: soft outer rim of opaque contact shadow
        "................................",  # 31
    ]

    stamp_layer(draw, 0, 0, rows, legend, 32)
    return img


def draw_plank_hat_dryer():
    """
    fa-lodge-plank-hat-dryer (32x48):
    Plain crafted wooden 3-peg stand on a 4-arm cross-shaped plank base in strict
    3/4 top-down view, with a bare square post cap rising above the pegs, an empty
    turned wooden peg on the upper-right, a spruce-green felt hunting hat (with
    pinched crown, brown leather hatband, and small feather) hanging on the
    upper-left peg, and a red woven wool scarf hanging on the mid-right peg.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Layer 1: Milled wooden post, bare top cap, 3 turned pegs, cross-shaped plank base & shadow
    stand_legend = {
        "s": PAL["pavement"][0],
        "S": PAL["asphalt"][0],
        "c": PAL["cedar"][0],
        "1": PAL["cedar"][1],
        "2": PAL["cedar"][2],
        "3": PAL["cedar"][3],
        "4": PAL["cedar"][4],
        "5": PAL["cedar"][5],
        "6": PAL["cedar"][6],
    }

    stand_rows = [
        "................................",  # 00
        "................................",  # 01
        "..............cccc..............",  # 02: bare wooden post cap top outline
        ".............c6655c.............",  # 03: square 3/4 top plane of milled wooden post
        ".............c6554c.............",  # 04: square 3/4 top plane of milled wooden post
        ".............c5443c.............",  # 05: front cap bevel
        ".............c2112c.............",  # 06: carved furniture collar groove
        ".............c5442c...cc........",  # 07: bare upper post + Peg 1 (empty) knob top
        ".............c5442c.cc65c.......",  # 08: Peg 1 lit wooden knob top plane
        ".............c5442cc5553c.......",  # 09: Peg 1 angled wooden shaft
        ".............c544224432cc.......",  # 10: Peg 1 mortise join into post
        ".............c5442232cc.........",  # 11: Peg 1 shaded underside
        ".........cc..c5442ccc...........",  # 12: Peg 2 (upper-left) knob top + Peg 1 base
        "........c65ccc5442c.............",  # 13: Peg 2 knob
        "........c555445442c.............",  # 14: Peg 2 shaft joining post
        "........cc34335442c.............",  # 15: Peg 2 mid shaft
        "..........cc335442c.............",  # 16: Peg 2 wooden stem visible under hat brim
        "...........ccc5442c....cc.......",  # 17: Peg 2 bottom outline + Peg 3 (mid-right) knob top
        ".............c5442c..cc65c......",  # 18: Peg 3 knob
        ".............c5442cc55553c......",  # 19: Peg 3 shaft
        ".............c5442244432cc......",  # 20: Peg 3 mortise join
        ".............c54422332cc........",  # 21: Peg 3 underside
        ".............c5442ccc...........",  # 22: Peg 3 base outline
        ".............c5442c.............",  # 23: straight planed wooden post shaft
        ".............c5442c.............",  # 24
        ".............c5342c.............",  # 25: subtle vertical wood grain
        ".............c5342c.............",  # 26
        ".............c5342c.............",  # 27
        ".............c5442c.............",  # 28
        ".............c5442c.............",  # 29
        ".............c5432c.............",  # 30: subtle vertical wood grain
        ".............c5432c.............",  # 31
        ".............c5442c.............",  # 32
        ".............c5442c.............",  # 33
        ".....ccccc...c5442c...ccccc.....",  # 34: back-left & back-right arms of cross plank base
        "....c66555cc.c5442c.cc54443c....",  # 35: lit 3/4 top planes of back crossed plank arms
        "....c355555ccc5442ccc444442c....",  # 36: back arms angling into central lap joint
        "....sc223555c654423c444321cs....",  # 37: back arms thickness edge + central wooden collar
        ".....sccc225c554432c422cccs.....",  # 38: back arms bottom outline + collar block
        "........scc55c5442c44ccs........",  # 39: cross waist & mortised post foot
        "......ccc66554544334443ccc......",  # 40: front-left & front-right plank arms flaring forward
        "....cc666555544cc344444443cc....",  # 41: broad lit top planes of front crossed planks + lap seam
        "....c65555543cc21cc44444432c....",  # 42: front planks top planes + center notch
        "....c555543ccSSssSScc444432c....",  # 43: front plank ends top plane + center floor shadow
        "....c333222cSSS..SSSc222211c....",  # 44: 2px vertical front thickness faces of crossed planks
        "....c222211cSs....sSc211111c....",  # 45: lower row of front plank thickness faces
        "....sccccccs........sccccccs....",  # 46: crisp dark wood bottom outlines of front plank feet
        ".....sSSSSs..........sSSSSs.....",  # 47: soft opaque contact shadow under front plank feet
    ]
    stamp_layer(draw, 0, 0, stand_rows, stand_legend, 32)

    # Layer 2: Spruce-green felt hunting hat hanging on Peg 2 (upper-left, x=1..14, y=8..20)
    hat_legend = {
        "m": PAL["midori"][0],
        "1": PAL["midori"][1],
        "2": PAL["midori"][2],
        "3": PAL["midori"][3],
        "4": PAL["midori"][4],
        "5": PAL["midori"][5],
        "6": PAL["midori"][6],
        "b": PAL["cha"][1],
        "B": PAL["cha"][3],
        "L": PAL["cha"][5],
        "q": PAL["cream"][5],
        "o": PAL["orange"][4],
        "r": PAL["red"][3],
    }

    hat_rows = [
        "..bbmmmmmmm...",  # y=08: feather tip frame + smooth tailored crown top outline
        "..mq6642554m..",  # y=09: feather tip + 3/4 crown ridges & center pinch dent
        "..mo65324432m.",  # y=10: golden feather vane + deep pinched crown crease
        "..mr55544432m.",  # y=11: crimson feather base + rounded felt crown wall
        ".m4qL54443234m",  # y=12: feather quill tucked into band + side brim flare
        "m54LLBBBBbb43m",  # y=13: brown leather hatband wrapping base of crown
        "m643bBBBb4432m",  # y=14: lower curve of hatband + broad 3/4 top surface of brim
        "m6334555442mm.",  # y=15: wide felt brim + right rim above wooden peg stem
        "m663345443m...",  # y=16: upturned front-left brim rim; exposes peg join at x=12..13
        ".m6653333m....",  # y=17: upturned brim curl & shaded brim trough
        "..m266652m....",  # y=18: bright upturned front brim lip
        "...mm211m.....",  # y=19: shaded felt underside of upturned front brim
        "....mmmm......",  # y=20: crisp dark felt bottom outline
    ]
    stamp_layer(draw, 1, 8, hat_rows, hat_legend, 14)

    # Layer 3: Red woven wool scarf draped over Peg 3 (mid-right, x=18..29, y=16..33)
    scarf_legend = {
        "r": PAL["red"][0],
        "1": PAL["red"][1],
        "2": PAL["red"][2],
        "3": PAL["red"][3],
        "4": PAL["red"][4],
        "5": PAL["red"][5],
        "w": PAL["cream"][3],
        "W": PAL["cream"][5],
        "c": PAL["cedar"][0],
        "P": PAL["cedar"][3],
        "Q": PAL["cedar"][5],
        "K": PAL["cedar"][6],
    }

    scarf_rows = [
        "..rrrrr.....",  # y=16: rounded 3/4 top outline of scarf loop over peg
        ".r554ccr....",  # y=17: bright 3/4 top loop surface + peeking peg knob top
        "r454cKQcr...",  # y=18: wooden peg knob tip peeking through draped wool loop
        "r344cQPc3r..",  # y=19: lower half of peeking peg knob cradled by scarf
        "r234rcc432r.",  # y=20: knob bottom outline + scarf splitting into two tails
        "r12r444332r.",  # y=21: shaded back tail (left) & overlapping lit front tail (right)
        ".r12r44332r.",  # y=22: vertical wool folds
        ".r12r433322r",  # y=23: soft fabric drape widening gently
        ".r21r443321r",  # y=24: vertical rib highlights & right fold shade
        ".rwwr433321r",  # y=25: cream woven hem stripe on shorter back tail
        ".r21r443322r",  # y=26: back tail lower hem
        ".rrrrWWWwwrr",  # y=27: back tail bottom edge + 1st cream woven stripe on front tail
        "..2.r43332r.",  # y=28: back tail tassel + red band between stripes
        "..r.rWWWwwr.",  # y=29: back tassel tip + 2nd cream woven stripe on front tail
        "....r33221r.",  # y=30: front tail lower red hem
        "....rrrrrrr.",  # y=31: crisp dark wine-red bottom hem outline
        ".....3.3.2..",  # y=32: three spaced wool fringe strands
        ".....r.r.r..",  # y=33: fringe tips ending cleanly above cross-base plank
    ]
    stamp_layer(draw, 18, 16, scarf_rows, scarf_legend, 12)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-trail-blanket-pannier", (32, 32), draw_blanket_pannier()),
        ("fa-lodge-plank-hat-dryer", (32, 48), draw_plank_hat_dryer()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()