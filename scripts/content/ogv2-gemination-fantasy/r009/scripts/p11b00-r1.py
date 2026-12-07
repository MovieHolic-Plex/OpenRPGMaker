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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(hx)[:3]
    for ramp in PALETTE.values()
    for hx in ramp
}


def render_grid(rows, colormap):
    h = len(rows)
    w = len(rows[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} length {len(row)} != {w}")
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = colormap[ch]
    return img


def validate_image(img, expected_size, name):
    if img.mode != "RGBA" or img.size != expected_size:
        raise ValueError(f"{name}: invalid mode/size {img.mode} {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: disallowed RGB {(r, g, b)} at ({x}, {y})")


def build_desert_rose():
    # 16x16 gypsum rosette: radial cluster of flat thin sandy-pink/peach crystal blades
    # arranged like rose petals around a cupped center, each blade sporting a bright lit
    # top edge and deep ochre/dark clefts between petals, half buried in drifted sand.
    cmap = {
        "0": hex_to_rgba(PALETTE["aka"][0]),       # #2b1430 deepest outline / blade gap pit
        "1": hex_to_rgba(PALETTE["aka"][1]),       # #4a1c34 deep shadow cleft
        "2": hex_to_rgba(PALETTE["floorwood"][2]), # #804818 deep ochre cleft between front petals
        "3": hex_to_rgba(PALETTE["aka"][3]),       # #8e3c38 shaded lower petal face
        "4": hex_to_rgba(PALETTE["aka"][4]),       # #ac5640 mid terracotta crystal face
        "5": hex_to_rgba(PALETTE["aka"][5]),       # #c87850 warm peach blade body
        "6": hex_to_rgba(PALETTE["aka"][6]),       # #e0a070 lit peach blade upper face
        "7": hex_to_rgba(PALETTE["aka"][7]),       # #f0cc9c bright blade rim highlight
        "8": hex_to_rgba(PALETTE["kinari"][5]),    # #f6ead8 crisp sunlit crystal top edge
        "p": hex_to_rgba(PALETTE["pink"][4]),      # #e09aa8 sandy-pink crystal sheen
        "s": hex_to_rgba(PALETTE["cedar"][5]),     # #d2ac78 sunlit sand drift
        "d": hex_to_rgba(PALETTE["cedar"][3]),     # #9a7048 shaded sand mound
        "m": hex_to_rgba(PALETTE["soil"][1]),      # #44282a sand base outline / contact shadow
        "u": hex_to_rgba(PALETTE["soil"][0]),      # #2a1a24 deepest opaque contact shadow
    }

    rows = [
        ".....00..000....",
        "...0087007870...",
        "..08765116p630..",
        ".08654087043170.",
        ".054108767010630",
        "0872076415707530",
        "0p64102872086420",
        "0542870540764310",
        "0327p64128653200",
        ".01565327p542860",
        ".034542054327640",
        ".m02320233105420",
        "msd001233201320m",
        "mssdmm0000m00ddm",
        ".mdddduuuuudddm.",
        "...mmmuuuummm...",
    ]
    return render_grid(rows, cmap)


def build_mushroom_sandstone():
    # 32x32 rough layered orange sandstone mushroom rock in 3/4 top-down view:
    # - Irregular wind-eroded flat cap (~35% pale sunlit top plane + rugged layered cliff front)
    # - Distinct dark red sediment band wrapping across the front overhang + horizontal strata & pits
    # - Narrow notched eroded rock stem flaring into a craggy rocky pedestal + contact shadow
    cmap = {
        "0": hex_to_rgba(PALETTE["orange"][0]), # #4a2028 darkest sandstone outline / crevice
        "1": hex_to_rgba(PALETTE["orange"][1]), # #783420 dark burnt sandstone shadow / erosion pit
        "2": hex_to_rgba(PALETTE["orange"][2]), # #a85420 mid-dark orange rock strata
        "3": hex_to_rgba(PALETTE["orange"][3]), # #d07a2c core orange sandstone
        "4": hex_to_rgba(PALETTE["orange"][4]), # #e8a448 sunlit warm sandstone
        "5": hex_to_rgba(PALETTE["orange"][5]), # #f6cc7c pale sunlit cap top
        "6": hex_to_rgba(PALETTE["cream"][5]),  # #f2e8c4 bleached top-left rim highlight
        "r": hex_to_rgba(PALETTE["red"][1]),    # #641a30 dark red sediment band (shaded right)
        "R": hex_to_rgba(PALETTE["red"][2]),    # #8e2a30 dark red sediment band (front)
        "b": hex_to_rgba(PALETTE["red"][3]),    # #b84434 lit red-oxide sediment band (left)
        "c": hex_to_rgba(PALETTE["brick"][2]),  # #6b2c2b deep under-cap overhang cast shadow
        "s": hex_to_rgba(PALETTE["cha"][0]),    # #24142a ground contact shadow darkest
        "g": hex_to_rgba(PALETTE["soil"][1]),   # #44282a ground contact shadow / rocky crevice
        "e": hex_to_rgba(PALETTE["cedar"][3]),  # #9a7048 dusty talus stone mid
        "t": hex_to_rgba(PALETTE["cedar"][4]),  # #b88e5c dusty talus stone light
    }

    rows = [
        "..........00000..0000...........",
        ".......0006655400554400.........",
        ".....00666555443455544300.......",
        "....06655665432344554433200.....",
        "...0655445554434566554322320....",
        "..065543234555555544332123320...",
        ".06554443445665543223443332210..",
        ".055445555445544334554432123200.",
        "06554334555444455554433344332210",
        "05665545665554456554443444332210",
        "03443323444332234433221233221110",
        "02332122332212223322121122111210",
        "0b33322333322133322212221112110.",
        "0RRbbRRRRRbbRRRRRRRRrrr1r1rr10..",
        "0rRRRRrRRRRRRRRrrr1rrrrrr1rr0...",
        ".0233212333221233221122111210...",
        ".0122332212233221122111211100...",
        "..00112221111222111110110000....",
        "....000c0cc1cc0ccc0c0000........",
        ".......00cccc1cc1cc00...........",
        ".........00c1121c100............",
        "..........023212110.............",
        ".........0034321r10.............",
        ".........02332121100............",
        "........003432212110............",
        ".......023432112211200..........",
        ".....0034432123211221100........",
        "....0344322123321221121100......",
        "...023321g123221111g1121110.....",
        "..0t2211gg012110110gg0111e10....",
        "..0gg00gss00000ss00ssg000gg0....",
        "....ssssssssssssssssssssss......",
    ]
    return render_grid(rows, cmap)


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-stone-desert-rose": ((16, 16), build_desert_rose()),
        "fa-mushroom-sandstone": ((32, 32), build_mushroom_sandstone()),
    }

    for sprite_id, (expected_size, img) in sprites.items():
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()