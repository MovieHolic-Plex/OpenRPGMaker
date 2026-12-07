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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_map(img, rows, cmap, ox=0, oy=0):
    px = img.load()
    w, h = img.size
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in cmap and cmap[ch] is not None:
                nx, ny = ox + x, oy + y
                if 0 <= nx < w and 0 <= ny < h:
                    px[nx, ny] = cmap[ch]


def verify_sprite(img, name):
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_chain_pile():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    K = PAL["kuro"]
    W = PAL["kawara"]
    I = PAL["ink"]

    cmap = {
        ".": None,
        "s": I[0],   # Contact shadow
        "0": K[0],   # Deepest outline (#14121f)
        "1": K[1],   # Dark shadow metal (#201e30)
        "2": K[2],   # Low mid blue-black (#2f2e42)
        "3": K[3],   # Mid blue-black (#414257)
        "4": K[4],   # Lit blue-iron (#575a6c)
        "5": K[5],   # Bright steel-blue edge (#727685)
        "6": K[6],   # Specular glint (#949aa2)
        "b": W[2],   # Secondary cool blue-iron (#3b4263)
        "B": W[3],   # Secondary lit cool blue-iron (#51597c)
    }

    # 32x16: Oversized blue-black iron links in a low heap,
    # one oval link tilted upright on top (cols 12..20, rows 1..8),
    # and the last two links stretched flat across the foreground (rows 10..14).
    rows = [
        ".............00000..............",
        "............0456530.............",
        "...........043000210............",
        "......0000.0420.0210.0000.......",
        "....00344300320.02100344300.....",
        "...03455421033000210bB432100....",
        "..034200012003443210b2000210....",
        "..032100012100332100210002100...",
        ".02334432112300000123344321120..",
        ".01223321001234432112233210010..",
        "..00000003455432000000003454300.",
        "...s0345654321012340034565432120",
        "..ss0342000012002454342000012110",
        "..ss023444432100123323444432110.",
        "...ss012222110s.s0110012222110s.",
        "....ssssssssss...sssssssssssss..",
    ]
    put_map(img, rows, cmap)
    return img


def draw_charcoal_scuttle():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    R = PAL["red"]
    B = PAL["brick"]
    K = PAL["kuro"]
    S = PAL["steel"]
    O = PAL["orange"]
    I = PAL["ink"]

    cmap = {
        ".": None,
        "s": I[0],   # Contact shadow
        # Loop handle & worn front lip (steel/kuro ramp)
        "k": K[0],   # Dark iron outline
        "h": K[2],   # Handle dark metal
        "H": K[4],   # Handle mid metal
        "w": S[5],   # Worn bright metal lip (#a8aeb0)
        "W": S[6],   # Specular worn lip glint (#cdd2d0)
        # Angular black coal chunks
        "c": K[0],   # Deep coal crevice
        "C": K[1],   # Dark coal face
        "g": K[2],   # Mid coal facet
        "G": K[3],   # Lit angular coal edge
        "e": O[3],   # Warm ember/dust speck in coal
        # Squat red iron scuttle body
        "0": B[0],   # Darkest red-iron outline (#2e1830)
        "1": R[0],   # Deep shadow red (#3a1030)
        "2": R[1],   # Dark red iron (#641a30)
        "3": R[2],   # Mid red iron (#8e2a30)
        "4": R[3],   # Lit red iron (#b84434)
        "5": R[4],   # Bright highlight red-orange (#d86a44)
    }

    # 16x16: Squat red iron scuttle in 3/4 top-down view.
    # High sloping scoop mouth open toward front-right/top, full of angular black coal,
    # thick loop handle arching over the back-left, bright worn front lip on the scoop edge.
    rows = [
        "...kkkkk........",
        "..kHwwwHk.......",
        ".kHwkkk00000....",
        ".kHk004554320...",
        ".kHk054cCGc320..",
        "..k054cGCgCc420.",
        "..044cCgCGcGc420",
        "..043cGCecGCgW20",
        "..0433cCgCGcWw10",
        "..03443cGCgwW210",
        "..023455wWWW3210",
        "..02334444332110",
        "...012333322110.",
        "...s0112221100s.",
        "...ss00000000ss.",
        "....ssssssssss..",
    ]
    put_map(img, rows, cmap)
    return img


def draw_bell_casting():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    C = PAL["cha"]
    Y = PAL["yellow"]
    S = PAL["straw"]
    E = PAL["earth"]
    K = PAL["kuro"]
    R = PAL["rooftile"]

    cmap = {
        ".": None,
        # Sand bed & contact shadow
        "s": C[0],   # Deep contact shadow on sand
        "d": S[0],   # Dark sand border (#3c3020)
        "D": S[1],   # Shadowed sand (#5f5230)
        "m": E[2],   # Warm disturbed foundry sand (#8d6b4f)
        "n": S[2],   # Mid sand (#857644)
        "N": S[3],   # Lit sand (#aa9c5c)
        "l": S[4],   # Bright sand grain (#cabe7c)
        "L": S[5],   # Specular sand grain (#e4dca4)
        # Unfinished cast bronze bell & sprue
        "0": C[0],   # Darkest bronze outline (#24142a)
        "1": C[1],   # Deep bronze shadow (#3d1f30)
        "2": C[2],   # Dark oxidized bronze (#5a2e33)
        "3": C[3],   # Low-mid bronze (#77423a)
        "4": C[4],   # Mid cast bronze (#95593f)
        "5": C[5],   # Warm lit bronze (#b47a4c)
        "6": C[6],   # Bright bronze highlight (#d0a068)
        "7": C[7],   # Specular bronze glint (#e8c890)
        # Raw brassy/golden highlights & rough seam flash
        "y": Y[2],   # Raw brass mid (#aa8024)
        "Y": Y[3],   # Raw brass bright (#d4ac38)
        "r": R[4],   # Coppery casting tint (#c67832)
        "k": K[1],   # Burnt foundry slag/mold crust (#201e30)
    }

    # 32x32: Unfinished bronze bell resting mouth-down on foundry sand,
    # rough tree-like casting sprue funnel rising from its crown (rows 1..7),
    # 3/4 top-down crown oval visible (rows 6..12),
    # ragged raised parting seam running down the front to the flared skirt (cols 15..17),
    # resting in a bed of disturbed molding sand (rows 21..30).
    rows = [
        "................................",
        "...........000000000............",
        "..........05676544310...........",
        "..........04565322310...........",
        "...........035643210............",
        "............0465320.............",
        ".........000046Y420000..........",
        ".......00456656Y43332100........",
        "......045677654Y544332110.......",
        ".....04677665436Y433322110......",
        ".....05665544435Y343322110......",
        "....04554433322462333221110.....",
        "....046555444336Y2443322110.....",
        "....046765544325Y3333221110.....",
        "....046765544336Y2332221110.....",
        "....035665443325Y4332211110.....",
        "....035665443336r2322211110.....",
        "...0345665443325Y33221111110....",
        "...0356765443236Y23221111110....",
        "..03456765443325Y432211111110...",
        "..04567765433236Y232211111110...",
        ".d04677655443326Y3322111110110d.",
        "dN04676654433236Y4222111110110nd",
        "dL03566554433225Y2322111111000nd",
        "dNl0356655443336Y33221111110sDnd",
        "dNLn034565544325Y4322211110ssDnd",
        ".dNLn00345544336Y232211100sssDd.",
        ".dNllNn000344435Y3221000ssssDDd.",
        "..dNlllNNn00000000000ssssssDDd..",
        "...ddNNlllNNNnnnnmmDDDDDDDDdd...",
        ".....ddddNNNNNnnnnnnDDDDddd.....",
        ".........ddddddddddddddd........",
    ]
    put_map(img, rows, cmap)
    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-chain-pile": (draw_chain_pile(), (32, 16)),
        "fa-charcoal-scuttle": (draw_charcoal_scuttle(), (16, 16)),
        "fa-bell-casting": (draw_bell_casting(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: Expected RGBA mode, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        verify_sprite(img, sprite_id)
        img.save(out_dir / f"{sprite_id}.png", format="PNG")


if __name__ == "__main__":
    main()