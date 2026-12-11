#!/usr/bin/env python3
"""Bespoke Carbon-Medium 1-pass pixel generator for gothic_manor-b04 (10 items).

Every sprite is individually hand-authored on its exact pixel grid with zero
shared box templates, locked strictly to harness/object-gen-v2/palettes/gothic-manor.json,
binary alpha (0 or 255), and zero pure black (#000000).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/gothic-manor.json"
OUT_DIR = Path(__file__).resolve().parent / "gothic_manor-b04_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


def canvas_from_grid(
    rows: list[str], cmap: dict[str, tuple[int, int, int, int]]
) -> Image.Image:
    h = len(rows)
    w = len(rows[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != {w}: {row!r}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            px[x, y] = cmap[ch]
    return img


def put_pts(
    img: Image.Image,
    pts: list[tuple[int, int]],
    col: tuple[int, int, int, int],
) -> None:
    px = img.load()
    w, h = img.size
    for x, y in pts:
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = col


# ---------------------------------------------------------------------------
# 1. gm-rock-moss (32x32): 이끼 덮인 바위
#    Chiseled, angular multi-tiered Gothic slate boulder (distinct flat planes
#    per step) with lush velvety moss blankets draping over upper ledges
# ---------------------------------------------------------------------------
def build_gm_rock_moss(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "I": R["ink"][0],       # contact shadow
        "0": R["kuro"][0],      # dark slate cleft / outline
        "1": R["stone"][1],     # shaded right-facing fracture face
        "2": R["stone"][2],     # mid-dark vertical rock face
        "3": R["stone"][3],     # mid-lit vertical/angled rock facet
        "4": R["stone"][4],     # flat upper-left rock plane
        "5": R["stone"][5],     # bright flat top plane / crisp arris
        "6": R["stone"][6],     # sharp corner arris gleam
        "m": R["moss"][0],      # moss overhang shadow
        "n": R["midori"][1],    # deep damp moss
        "o": R["midori"][2],    # mid-dark moss
        "p": R["midori"][3],    # mid moss blanket
        "q": R["midori"][4],    # lit top moss cluster
        "r": R["midori"][5],    # bright moonlit moss highlight
        "s": R["moss"][3],      # cool grey-green lichen
    }
    rows = [
        "................................",
        "................................",
        "................................",
        "........00000000000.............",
        ".......0qqrrqqppqpq00...........",
        "......0qrqqppqqooqpqp00.........",
        ".....05qqppqooppooooppn0........",
        "....0655qppooppooonnoon0........",
        "....05444mmnommmoonmmn1000000...",
        "....054444433mm222m11104555440..",
        "...05433333333222211105655pq430.",
        "...0433333332022211105544pqqpo20",
        "...043333322012211105544ppooqon0",
        "...033332220112111054444mmnomm10",
        "..003322000011111005555544332110",
        ".0450000455500000333333322211110",
        "05655556554444303333332220111110",
        "05544444444pq430333322220111110.",
        "0544444444pqqpo0333222201211110.",
        "0655555444mooon033222202221110..",
        "033333333222m21022222022211110..",
        "03333332222022102222022211110I..",
        "03333222220121102210222111110II.",
        "0332222220111110110221111110III.",
        "022222210111111010121111100IIII.",
        ".022211101111110011111100IIIIII.",
        "..002111011111110111100IIIIIII..",
        "...I00110111111100000IIIIIIIII..",
        "....II00001111100IIIIIIIIIIII...",
        "......IIII00000IIIIIIIIIIII.....",
        ".........IIIIIIIIIIIIIIII.......",
        "................................",
    ]
    img = canvas_from_grid(rows, cmap)
    put_pts(img, [(11, 5), (15, 6), (25, 11)], R["moss"][4])
    return img


# ---------------------------------------------------------------------------
# 2. gm-rocks-small (16x16): 돌무더기
#    Three crisp angular faceted stone shards clustered with bright flat tops
# ---------------------------------------------------------------------------
def build_gm_rocks_small(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "I": R["ink"][0],
        "0": R["kuro"][0],
        "1": R["stone"][1],
        "2": R["stone"][2],
        "3": R["stone"][3],
        "4": R["stone"][4],
        "5": R["stone"][5],
        "6": R["stone"][6],
        "m": R["midori"][2],
        "p": R["midori"][4],
    }
    rows = [
        "................",
        "................",
        "................",
        "...000000.......",
        "..06555440......",
        ".055444pm200000.",
        ".065544210655440",
        ".033322105544430",
        ".022000006554310",
        "..00655440222110",
        ".056544430221110",
        ".06554321011110I",
        ".0332221100000II",
        "..0221110IIIIIII",
        "...00000IIIII...",
        "................",
    ]
    return canvas_from_grid(rows, cmap)


# ---------------------------------------------------------------------------
# 3. gm-roses-dead (32x16): 시든 장미 덤불(검붉은 꽃)
#    Asymmetric, organic thorny withered rose bush with 5 bowed blood-crimson
#    roses at varied heights and scattered fallen crimson petals
# ---------------------------------------------------------------------------
def build_gm_roses_dead(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "I": R["ink"][0],       # ground shadow & deep interior hollow
        "0": R["darkwood"][0],  # dark woody cane outline
        "1": R["darkwood"][2],  # dark thorny cane
        "2": R["wood"][2],      # mid woody stem
        "3": R["wood"][4],      # moonlit upper cane
        "t": R["cedar"][4],     # sharp pale thorn barb
        "g": R["moss"][1],      # dark withered leaf
        "h": R["moss"][2],      # mid withered blue-green leaf
        "l": R["moss"][3],      # lit withered leaf cluster
        "m": R["midori"][2],    # bowed calyx / sepal
        "r": R["maple"][0],     # darkest blood-rose fold
        "s": R["maple"][2],     # deep crimson rose body
        "u": R["maple"][3],     # lit dark-red petal
        "v": R["red"][3],       # crimson petal highlight
        "p": R["red"][2],       # fallen crimson petal
    }
    rows = [
        "................................",
        ".........0000...................",
        ".......00lhh300....0000.........",
        "....00t3hlgh23t0.00lhhl00.......",
        "..00lh22gImuv12003hgh23ht00.....",
        ".0tlgh1200sur01322gI1muv1lh00...",
        ".0hg21muv00r0I12g10I0sur02gh3t0.",
        "0t2100sur0II12310muv00r0121gh210",
        "021g100r01221g1I0sur0II120muv120",
        "0121210I01g1012100r01211I0sur010",
        ".01muv01210II01210I01g21200r010.",
        ".00sur0100IIII010IIII011000010I.",
        "..I0r00IIIIIIII0IIIIII00III00II.",
        ".p.IIIIIIIIpIIIIIIpsIIIIIIIIII..",
        "...pu............p......p.u.....",
        "................................",
    ]
    return canvas_from_grid(rows, cmap)


# ---------------------------------------------------------------------------
# 4. gm-sarcophagus (32x32): 석관(박공 뚜껑·조각)
#    Strict 3/4 weathered marble sarcophagus: clear two-slope gabled lid
#    (darker away-facing back slope + bright ridge spine + broad front slope),
#    carved front skull relief flanked by continuous Gothic frieze bands, plinth
# ---------------------------------------------------------------------------
def build_gm_sarcophagus(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "I": R["ink"][0],
        "0": R["kuro"][0],
        "1": R["stone"][1],
        "2": R["stone"][2],
        "3": R["stone"][3],
        "4": R["stone"][4],
        "5": R["stone"][5],
        "6": R["stone"][6],
        "w": R["coolwhite"][3],
        "W": R["coolwhite"][4],
        "X": R["coolwhite"][5],
        "n": R["midori"][1],
        "o": R["midori"][2],
        "p": R["midori"][3],
        "q": R["moss"][3],
    }
    rows = [
        "................................",
        "................................",
        "..0000000000000000000000000000..",
        "..0222222122222332222212222210..",
        "..0333333233333443333323333310..",
        ".0043333323333344333pq233332100.",
        ".0WXXXXXXX6XXXXXXXXXX6pXXXXXXW0.",
        ".00W55555455555XX555poq55555400.",
        "..0W5www535www5WW5w4oon5www430..",
        "..0555554355555WW5541oo5554420..",
        "..0544444244444554421444444320..",
        "..0443333233333443323333333210..",
        "..0WWWWWW5WWWWWWWWWW5WWWWWWW40..",
        "..0222222122222222221222222110..",
        "...00000000000000000000000000...",
        "...03222222222222222222222110...",
        "...04311111110000001111111210...",
        "...04312222210WWWW01222221210...",
        "...0434555554WXXXXW4555553210...",
        "...0432343432W0WW0W2343432210...",
        "...04345555541W00W14555553210...",
        "...04311111110W44W01111111210...",
        "...04312222210144101222221210...",
        "...03223333321000012333332110...",
        "...02111111111111111111111110...",
        ".0005WWWWWWWWWWWWWWWWWWWWW54000.",
        ".0W5444444444444444444444433320.",
        ".033222pqq222222222222222221110.",
        ".02111oonn111111111111111111110I",
        ".000000000000000000000000000000I",
        "..IIIIIIIIIIIIIIIIIIIIIIIIIIIIII",
        "................................",
    ]
    return canvas_from_grid(rows, cmap)


# ---------------------------------------------------------------------------
# 5. gm-shovel-mound (16x16): 흙더미에 꽂힌 삽
#    Freshly dug clodded earthen mound with gravedigger's D-handle shovel
# ---------------------------------------------------------------------------
def build_gm_shovel_mound(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "I": R["ink"][0],
        "0": R["darkwood"][0],
        "c": R["cha"][3],
        "C": R["cha"][5],
        "G": R["cha"][6],
        "s": R["steel"][1],
        "S": R["steel"][3],
        "L": R["steel"][5],
        "W": R["steel"][6],
        "d": R["soil"][0],
        "e": R["soil"][1],
        "f": R["soil"][2],
        "g": R["soil"][3],
        "h": R["soil"][4],
        "H": R["soil"][5],
    }
    rows = [
        ".........0000...",
        "........0GGCC0..",
        "........0G..c0..",
        "........00GC00..",
        ".........0Gc0...",
        "........0Gc0....",
        ".....0000LS00...",
        "....0WWLLSLSs0..",
        "...0dWLLLSSs00..",
        "..0gh0LLSss0hg0.",
        ".0hHHh0SSs0hHhg0",
        "0hHghgf000gfggfe",
        "0hgffeedfefeefed",
        "0efeedddeddddddI",
        ".0ddddddddddddII",
        "..IIIIIIIIIIIII.",
    ]
    img = canvas_from_grid(rows, cmap)
    put_pts(img, [(4, 11), (12, 11)], R["stone"][3])
    return img


# ---------------------------------------------------------------------------
# 6. gm-sign-gallery (16x32): 미술관 안내판(액자 그림 판)
#    Wooden easel signboard (no text): 3/4 dark walnut roof canopy (visible top),
#    antique gold picture frame with Gothic moonlit tower art, two carved legs
# ---------------------------------------------------------------------------
def build_gm_sign_gallery(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "I": R["ink"][0],
        "0": R["darkwood"][0],
        "1": R["darkwood"][1],
        "2": R["wood"][2],
        "3": R["wood"][3],
        "4": R["wood"][4],
        "5": R["wood"][5],
        "6": R["floorwood"][4],
        "b": R["cha"][3],
        "g": R["cha"][5],
        "G": R["orange"][4],
        "Y": R["orange"][5],
        "n": R["navy"][0],
        "N": R["navy"][2],
        "B": R["blue"][2],
        "M": R["coolwhite"][5],
        "k": R["kuro"][0],
        "t": R["glass"][3],
        "m": R["moss"][1],
    }
    rows = [
        "................",
        ".......00.......",
        "......0YG0......",
        ".00000465400000.",
        ".06655454444330.",
        ".05544343333220.",
        ".06655544444330.",
        ".02221122111110.",
        "..000000000000..",
        "..01YGGGGGGY10..",
        "..01GYgggggb10..",
        "..01gNnnnnnb10..",
        "..01gNMMnnnb10..",
        "..01gNMMnknb10..",
        "..01gBBBBkkb10..",
        "..01gBBkYGkb10..",
        "..01gBkkkkkb10..",
        "..01gmttttmb10..",
        "..01gmmttmmb10..",
        "..01gbbbbbbb10..",
        "..01YggggggY10..",
        ".00011111111000.",
        ".065544YG443320.",
        ".022111bb111110.",
        "..004300003200..",
        "...0433333320...",
        "...0420..0320...",
        "...0420..0320...",
        "...0420..0320...",
        "...0Gg0..0gb0...",
        "...000I..I000I..",
        "....III...IIII..",
    ]
    return canvas_from_grid(rows, cmap)


# ---------------------------------------------------------------------------
# 7. gm-stanchion (32x16): 관람 차단 줄(놋쇠 기둥 둘·붉은 줄)
#    Two antique brass posts with spherical finials, 3/4 elliptical bases,
#    and plush catenary crimson velvet barrier rope outlined in deep blood-red
# ---------------------------------------------------------------------------
def build_gm_stanchion(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "I": R["ink"][0],
        "0": R["kuro"][0],
        "c": R["cha"][0],
        "d": R["cha"][1],
        "b": R["cha"][3],
        "g": R["cha"][5],
        "G": R["orange"][4],
        "Y": R["orange"][5],
        "W": R["cha"][7],
        "r": R["maple"][0],
        "R": R["red"][1],
        "V": R["red"][2],
        "H": R["red"][4],
    }
    rows = [
        "................................",
        "....000.................000.....",
        "...0WYG0...............0WYG0....",
        "...0GYb0...............0GYb0....",
        "....0g0.................0g0.....",
        "...0YGbG0.............0gYGb0....",
        "....0Gb0GHr.........rHG0Gb0.....",
        "....0Gb0rVHHr.....rHHVr0Gb0.....",
        "....0Gb0.rrVHHrrrHHVrr.0Gb0.....",
        "....0Gb0...rrVHHHVrr...0Gb0.....",
        "...00Gb00....rrrrr....00Gb00....",
        "..0WYGGgb0...........0WYGGgb0...",
        ".0YGGggbbd0.........0YGGggbbd0..",
        ".0gbbbbddd0I........0gbbbbddd0I.",
        "..00000000II.........00000000II.",
        "...IIIIIIII...........IIIIIIII..",
    ]
    return canvas_from_grid(rows, cmap)


# ---------------------------------------------------------------------------
# 8. gm-stump (16x16): 고목 그루터기(도끼)
#    Gnarled tree stump with distinct concentric growth rings on 3/4 oval cut
#    top and woodcutter's steel axe embedded diagonally into right edge
# ---------------------------------------------------------------------------
def build_gm_stump(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "I": R["ink"][0],
        "0": R["darkwood"][0],
        "1": R["darkwood"][1],
        "2": R["wood"][2],
        "3": R["wood"][3],
        "4": R["wood"][4],
        "c": R["floorwood"][2],
        "C": R["cedar"][4],
        "L": R["cedar"][5],
        "P": R["cedar"][6],
        "h": R["cha"][3],
        "H": R["cha"][5],
        "Y": R["cha"][6],
        "s": R["steel"][2],
        "S": R["steel"][4],
        "W": R["steel"][6],
        "o": R["midori"][1],
        "m": R["midori"][2],
        "M": R["midori"][4],
    }
    rows = [
        ".............00.",
        "............0YH0",
        "..........00Yh0.",
        ".........0WWS0..",
        "..0000000WSSs0..",
        ".01PLLLC0WSs10..",
        ".0LccccL0Ss020..",
        ".0LcLLcL00CL10..",
        ".01LccLLCCC210..",
        "..043LLLL32210..",
        "..043102310210..",
        ".04321022102110.",
        "043Mmo0221012110",
        "021mm0I010I0110I",
        ".0000II.0II.00II",
        "..IIII......III.",
    ]
    return canvas_from_grid(rows, cmap)


# ---------------------------------------------------------------------------
# 9. gm-sundial (16x32): 해시계 받침
#    Square stone garden pedestal with generous 3/4 horizontal capital table,
#    fitted antique brass sundial disc, delicate triangular gnomon & cast shadow
# ---------------------------------------------------------------------------
def build_gm_sundial(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "I": R["ink"][0],
        "0": R["kuro"][0],
        "1": R["stone"][1],
        "2": R["stone"][2],
        "3": R["stone"][3],
        "4": R["stone"][4],
        "5": R["stone"][5],
        "6": R["coolwhite"][4],
        "d": R["cha"][0],
        "c": R["cha"][2],
        "b": R["cha"][4],
        "g": R["cha"][5],
        "G": R["orange"][4],
        "Y": R["orange"][5],
        "W": R["cha"][7],
        "m": R["midori"][1],
        "o": R["midori"][2],
        "p": R["midori"][3],
        "q": R["midori"][4],
    }
    rows = [
        "................",
        "................",
        "................",
        "................",
        ".......00.......",
        "..00000WY000000.",
        "..0655cWYcdd430.",
        "..054cgWYgdcb30.",
        "..054gGWWgbgc30.",
        "..054cgggggbc30.",
        "..0444cccccc330.",
        "..0444444443330.",
        "..0665555555440.",
        "..0222222222110.",
        "...00000000000..",
        "...04322222qp0..",
        "...05411111om0..",
        "...05413332120..",
        "...05413222120..",
        "...04313222120..",
        "...04313222110..",
        "...04313222110..",
        "...04313222110..",
        "...04312221110..",
        "...03222222110..",
        "..0065555554300.",
        "..0654444443320.",
        "..04pq222222110.",
        "..03oom11111110I",
        "..0000000000000I",
        "...IIIIIIIIIIIII",
        "................",
    ]
    return canvas_from_grid(rows, cmap)


# ---------------------------------------------------------------------------
# 10. gm-thornbush (16x16): 가시나무 덤불
#     Asymmetric rounded snarl of blackthorn stems: moonlit upper boughs,
#     deep pitch-dark interior hollows, and sharp outward thorns
# ---------------------------------------------------------------------------
def build_gm_thornbush(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "I": R["ink"][0],       # pitch-dark hollow core & ground shadow
        "0": R["kuro"][0],      # dark ironwood outline
        "1": R["darkwood"][1],  # dark tangled stem
        "2": R["darkwood"][3],  # mid-dark thorny branch
        "3": R["wood"][3],      # lit upper branch
        "4": R["wood"][4],      # bright upper-left branch
        "5": R["kuro"][5],      # cool moonlit bark highlight
        "t": R["cedar"][4],     # sharp pale thorn spike
        "m": R["moss"][2],      # dry lichen fleck
    }
    rows = [
        "................",
        "......t00...t...",
        "...00454300340..",
        "..t4532I034323t.",
        ".0342I0232I02320",
        ".t321342I0231I2t",
        "032I02m101321010",
        "t21012I0II012310",
        "02121II1210I02t0",
        "01210I1202120120",
        ".t10II21I012101t",
        ".0112101210I120.",
        "..0010II012100I.",
        "...I00IIII000II.",
        "....IIIIIIIIII..",
        "................",
    ]
    return canvas_from_grid(rows, cmap)


BUILDERS = {
    "gm-rock-moss": (32, 32, build_gm_rock_moss),
    "gm-rocks-small": (16, 16, build_gm_rocks_small),
    "gm-roses-dead": (32, 16, build_gm_roses_dead),
    "gm-sarcophagus": (32, 32, build_gm_sarcophagus),
    "gm-shovel-mound": (16, 16, build_gm_shovel_mound),
    "gm-sign-gallery": (16, 32, build_gm_sign_gallery),
    "gm-stanchion": (32, 16, build_gm_stanchion),
    "gm-stump": (16, 16, build_gm_stump),
    "gm-sundial": (16, 32, build_gm_sundial),
    "gm-thornbush": (16, 16, build_gm_thornbush),
}


def main() -> None:
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, (w, h, fn) in BUILDERS.items():
        img = fn(ramps)
        assert img.size == (w, h), f"{item_id}: expected {(w, h)}, got {img.size}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path)
        print(f"Wrote {out_path.name} ({w}x{h})")


if __name__ == "__main__":
    main()
