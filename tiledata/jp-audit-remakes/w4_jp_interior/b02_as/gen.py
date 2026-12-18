#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b02_as.

Generates 6 Gold-standard 16x16 (1x1) 3/4 top-down RPG interior props for the
abandoned Japanese school (`jp-in-as`):
  1. jp-ogv2-in-as-exit-light.png    (16x16) - Dying emergency exit sign on rusted mount
  2. jp-ogv2-in-as-floor-hole.png    (16x16) - Rotted wooden floor hole w/ north plank thickness & subfloor joist
  3. jp-ogv2-in-as-item-diary.png    (16x16) - Half-open cardboard box w/ indigo diary & grey-ruled yellowed papers
  4. jp-ogv2-in-as-music-chair-n.png (16x16) - North-facing dusty music room steel-pipe chair
  5. jp-ogv2-in-as-podium-broken.png (16x16) - Split & right-collapsed broken wooden lectern w/ front hole & mold
  6. jp-ogv2-in-as-puddle.png        (16x16) - Rainwater puddle reflecting a streak of window light

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


def render_grid(filename: str, grid: list[list[RGBA]]) -> Path:
    assert len(grid) == 16, f"{filename}: expected 16 rows, got {len(grid)}"
    im = Image.new("RGBA", (16, 16), CLEAR)
    px = im.load()
    for y, row in enumerate(grid):
        assert len(row) == 16, f"{filename} row {y}: expected 16 cols, got {len(row)}"
        for x, col in enumerate(row):
            if col[3] != 0:
                assert col[3] == 255 and col[:3] != (0, 0, 0), f"{filename} ({x},{y}): invalid pixel {col}"
                px[x, y] = col
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / filename
    im.save(out, format="PNG")
    return out


# =============================================================================
# 1. jp-ogv2-in-as-exit-light.png (16x16) - 꺼져 가는 비상구 등
#    Dimly glowing emergency exit sign: dark green acrylic panel with white
#    arrow ONLY (no person figure), small red indicator light at upper-right,
#    3/4 rusted steel housing & oxidized iron mounting base.
# =============================================================================
def gen_exit_light() -> Path:
    S0, S1, S2, S3, S4, S5 = R["steel"][0], R["steel"][1], R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5]
    K0, K1 = R["kuro"][0], R["kuro"][1]
    C1, C2, C3, C4 = R["cha"][1], R["cha"][2], R["cha"][3], R["cha"][4]
    B1, B2, B3 = R["brick"][1], R["brick"][2], R["brick"][3]
    G0, G1, G2, G3 = R["green"][0], R["green"][1], R["green"][2], R["green"][3]
    M0, M1 = R["midori"][0], R["midori"][1]
    T0, T4 = R["teal"][0], R["teal"][4]
    W5, W6 = R["white"][5], R["white"][6]
    CW3, CW4 = R["coolwhite"][3], R["coolwhite"][4]
    R1, R4 = R["red"][1], R["red"][4]
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid: list[list[RGBA]] = [
        # y=0: top breathing room
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=1: rusted top conduit / mounting lugs
        [_,  _,  _,  _,  S2, C2, _,  _,  _,  _,  C2, S1, _,  _,  _,  _],
        # y=2: 3/4 steel box top plane (back edge)
        [_,  _,  S1, S3, S4, C3, S3, S3, S2, C2, S2, S2, S1, K1, _,  _],
        # y=3: 3/4 steel box top plane (brushed dusty metal + rust patch)
        [_,  S1, S4, S4, C4, B3, S3, S4, S3, S2, C3, S2, S1, K1, _,  _],
        # y=4: front-top steel brow catching dim top-left light
        [_,  S2, S5, S5, S4, C3, S4, S4, S3, C4, S3, S2, S1, K0, I1, _],
        # y=5: recessed upper shadow of dark-green sign face + red LED glow halo at x=11
        [_,  S2, M0, G0, G0, G1, G0, M0, M0, M0, M0, R1, M0, S1, K0, I1],
        # y=6: arrow upper wing tip (x=6) + small bright red indicator dot at upper-right (x=11)
        [_,  C2, G0, G1, G1, G2, CW4, G2, G1, M1, R1, R4, M0, S1, K0, I1],
        # y=7: arrow upper diagonal (x=7) + phosphor halo
        [_,  S2, G0, G1, G2, G2, T4, W6, G2, G1, M1, R1, M0, C2, K0, I1],
        # y=8: crisp white arrow horizontal shaft (x=3..8, tip at x=8; NO person icon)
        [_,  S1, G1, CW4, W5, W6, W6, W6, W6, G3, G1, M1, M0, B2, K0, I0],
        # y=9: arrow lower diagonal (x=7)
        [_,  C3, G0, M1, G2, G2, T4, W5, G2, G1, G0, M0, M0, S1, K0, I0],
        # y=10: arrow lower wing tip (x=6)
        [_,  B2, M0, G0, G1, G1, CW3, G1, G0, M0, M0, T0, M0, S1, K0, I0],
        # y=11: dim dying-tube bottom edge of green acrylic
        [_,  C1, M0, T0, G0, G0, G1, G0, M0, T0, M0, M0, T0, S0, K0, I1],
        # y=12: heavy rusted iron/steel lower sill & support tray (녹슨 쇠 받침)
        [_,  C2, C4, B3, S3, C3, S2, C3, B2, C2, S2, C3, C1, K1, I0, _],
        # y=13: rusted mounting flange & twin iron L-brackets underneath
        [_,  _,  I1, C3, B2, C1, K1, K1, K1, C1, C3, B1, K0, I0, I1, _],
        # y=14: bracket foot bolts & grounded contact shadow
        [_,  _,  _,  C1, K0, I0, I1, _,  I1, K0, C1, K0, I1, _,  _,  _],
        # y=15
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    return render_grid("jp-ogv2-in-as-exit-light.png", grid)


# =============================================================================
# 2. jp-ogv2-in-as-floor-hole.png (16x16) - 마루 구멍
#    Flush 3/4 rotted schoolhouse floorboard hole: staggered jagged broken plank
#    ends, clear 2px vertical plank cross-section thickness along the north edge,
#    deep subfloor darkness (non-black), and one horizontal structural joist.
# =============================================================================
def gen_floor_hole() -> Path:
    DW0, DW1, DW2, DW3 = R["darkwood"][0], R["darkwood"][1], R["darkwood"][2], R["darkwood"][3]
    W1, W2, W3, W4 = R["wood"][1], R["wood"][2], R["wood"][3], R["wood"][4]
    CD3, CD4, CD5 = R["cedar"][3], R["cedar"][4], R["cedar"][5]
    MO1 = R["moss"][1]
    S3 = R["steel"][3]
    K0 = R["kuro"][0]
    _ = CLEAR

    grid: list[list[RGBA]] = [
        # y=0: ragged outer rotted wood edge
        [_,   _,   _,   _,   _,   DW2, W3,  DW2, _,   _,   _,   DW2, W2,  _,   _,   _],
        # y=1: north floorboards top surface (4 planks separated by seams at x=4, 7, 10)
        [_,   _,   DW2, W4,  DW2, W4,  CD3, DW2, W3,  MO1, DW2, W4,  W3,  DW2, _,   _],
        # y=2: staggered jagged break begins on planks B (x=5..7) & D (x=11..13)
        [_,   DW2, W4,  CD4, DW3, CD5, W4,  CD4, W4,  CD3, DW2, CD4, W3,  W2,  DW1, _],
        # y=3: 2px vertical plank thickness under B & D; jagged splinter tips on A & C
        [_,   W2,  CD3, CD5, W3,  W2,  W1,  DW2, CD5, W4,  CD4, W2,  DW2, W3,  DW2, _],
        # y=4: full north plank vertical thickness (북쪽 가장자리 판자 두께) dropping into abyss
        [DW2, W4,  W2,  W2,  DW2, DW1, DW0, K0,  W2,  W2,  DW2, DW1, K0,  W2,  W3,  _],
        # y=5: lower cut thickness under A & C + deep subfloor void + split side planks
        [DW2, CD4, W3,  DW2, DW1, K0,  DW0, DW0, DW2, DW1, K0,  DW0, DW0, W1,  W2,  DW1],
        # y=6: deep subfloor darkness above joist + sharp left splinter tooth at x=3
        [_,   DW2, W4,  CD4, DW1, DW0, K0,  DW0, K0,  DW0, DW0, K0,  DW1, CD3, W2,  DW1],
        # y=7: subfloor void + tiny rusted floorboard nail (x=7) protruding from joist below
        [_,   W2,  W3,  DW1, K0,  DW0, DW0, S3,  DW0, K0,  DW0, DW0, W2,  W3,  DW2, _],
        # y=8: single structural subfloor timber joist (장선 하나) - 3/4 dusty top face
        [_,   DW2, CD3, DW2, W2,  W3,  CD3, W4,  W3,  W2,  DW3, DW2, DW1, W2,  DW1, _],
        # y=9: single structural subfloor timber joist - shaded vertical front face
        [_,   _,   W2,  W3,  DW1, DW2, W1,  W2,  DW2, DW1, DW1, DW0, W2,  MO1, DW1, _],
        # y=10: deep subfloor void below joist + first south splinter teeth jutting north
        [_,   DW2, W4,  DW1, K0,  DW0, CD4, DW0, K0,  DW0, CD4, K0,  DW1, W3,  DW2, _],
        # y=11: jagged broken south plank ends meeting subfloor darkness
        [_,   W2,  CD4, CD5, DW0, W3,  W4,  DW0, CD5, W3,  W4,  DW1, CD4, W2,  _,   _],
        # y=12: rotted south floorboards closing the rim (plank seams at x=4, 7, 10)
        [_,   DW2, W3,  W4,  DW2, W4,  CD3, DW2, W4,  MO1, DW2, W4,  W3,  DW2, _,   _],
        # y=13: irregular outer south wood edge
        [_,   _,   DW2, W3,  DW2, W3,  W2,  DW1, W3,  W2,  DW2, W3,  DW2, _,   _,   _],
        # y=14: subtle broken wood grain tail flush with floor
        [_,   _,   _,   DW1, _,   DW2, DW1, _,   _,   DW1, _,   _,   _,   _,   _,   _],
        # y=15
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
    ]
    return render_grid("jp-ogv2-in-as-floor-hole.png", grid)


# =============================================================================
# 3. jp-ogv2-in-as-item-diary.png (16x16) - 일기장 상자
#    Half-open weathered corrugated cardboard box containing one navy-cover
#    diary on the left and yellowed paper sheets with grey ruled lines only
#    (no letters) on the right.
# =============================================================================
def gen_item_diary() -> Path:
    W1, W2, W3, W4 = R["wood"][1], R["wood"][2], R["wood"][3], R["wood"][4]
    DW1 = R["darkwood"][1]
    CD3, CD4, CD5, CD6 = R["cedar"][3], R["cedar"][4], R["cedar"][5], R["cedar"][6]
    SO2 = R["soil"][2]
    ST3, ST4, ST5 = R["straw"][3], R["straw"][4], R["straw"][5]
    CR3, CR4, CR5 = R["cream"][3], R["cream"][4], R["cream"][5]
    NV0, NV1, NV2, NV3, NV4 = R["navy"][0], R["navy"][1], R["navy"][2], R["navy"][3], R["navy"][4]
    YL3 = R["yellow"][3]
    CN3 = R["concrete"][3]  # clean neutral grey for ruled lines on yellowed paper
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid: list[list[RGBA]] = [
        # y=0: top breathing room
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1: open back-left corrugated cardboard flap top edge
        [_,   _,   W2,  CD4, CD4, CD3, W2,  _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=2: sunlit open back-left flap + angled half-closed right flap top edge
        [_,   W2,  CD6, CD5, CD5, CD4, CD3, W2,  W2,  CD4, CD4, CD3, W2,  _,   _,   _],
        # y=3: back-left flap fold + slanted half-open right flap overhanging right side
        [_,   W2,  CD5, CD5, CD4, CD4, W3,  W2,  CD5, CD5, CD4, CD4, CD3, W2,  _,   _],
        # y=4: box back rim + half-closed right flap casting shadow into right corner
        [_,   W2,  W3,  W2,  W2,  W2,  W2,  W2,  W1,  CD5, CD4, CD3, W3,  W2,  _,   _],
        # y=5: outward left flap + indigo diary top (x=3..7) + yellowed paper top (x=8..11)
        [_,   CD5, W3,  NV1, NV4, NV3, NV3, NV2, CR4, CR5, ST5, W2,  W1,  W2,  _,   _],
        # y=6: indigo diary w/ tiny clasp (x=6) + yellowed paper w/ 1st grey ruled line (x=9..10)
        [_,   CD4, CD5, NV1, NV3, NV3, YL3, NV1, CR5, CN3, CN3, CR4, ST4, W2,  _,   _],
        # y=7: indigo diary lower cover + clean yellowed paper gap + 2nd sheet corner (x=12)
        [_,   W3,  CD5, NV1, NV3, NV2, NV2, NV1, CR5, CR5, CR4, ST5, CR3, W2,  _,   _],
        # y=8: diary cream page-block edge (x=4..7) + 2nd grey ruled line (x=9..10) on paper
        [_,   W2,  CD4, NV0, CR5, CR4, CR4, CR3, CR4, CN3, CN3, CR4, ST3, W2,  _,   _],
        # y=9: crisp sunlit 3/4 front corrugated cardboard rim lip
        [_,   _,   W2,  CD6, CD6, CD6, CD5, CD5, CD5, CD5, CD5, CD4, CD4, W2,  I1,  _],
        # y=10: vertical cardboard front wall w/ kraft packing-tape strip at x=7..8
        [_,   _,   W2,  CD4, CD4, CD3, W4,  ST3, ST3, W4,  CD3, W3,  W3,  W1,  I0,  _],
        # y=11: weathered cardboard front wall + subtle horizontal crease & right shading
        [_,   _,   W2,  CD4, W4,  W4,  CD3, ST3, ST3, W3,  W3,  SO2, W2,  W1,  I0,  _],
        # y=12: aged damp stain near bottom-right of cardboard box
        [_,   _,   W1,  W4,  W3,  W3,  W3,  W3,  W2,  W2,  SO2, W2,  W2,  DW1, I0,  _],
        # y=13: dark wood-tinted bottom crease of cardboard box (zero pure black)
        [_,   _,   DW1, W2,  W2,  W1,  W1,  W1,  W1,  W1,  DW1, DW1, DW1, DW1, I0,  _],
        # y=14: grounded contact shadow
        [_,   _,   _,   I0,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I1,  _],
        # y=15
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
    ]
    return render_grid("jp-ogv2-in-as-item-diary.png", grid)


# =============================================================================
# 4. jp-ogv2-in-as-music-chair-n.png (16x16) - 먼지 쌓인 음악실 의자(북향)
#    North-facing abandoned music-room tubular steel pipe chair:
#      - Dusty wooden seat pan jutting forward to the north (y=3..5)
#      - South curved plywood backrest rear face w/ twin steel pipe straps (y=6..8)
#      - Open backrest gap (y=9) & 4 splayed rusted steel pipe legs (y=9..14)
# =============================================================================
def gen_music_chair_n() -> Path:
    W1, W2, W3, W4 = R["wood"][1], R["wood"][2], R["wood"][3], R["wood"][4]
    DW1, DW2 = R["darkwood"][1], R["darkwood"][2]
    CD3, CD4, CD5 = R["cedar"][3], R["cedar"][4], R["cedar"][5]
    ST3, ST4, ST5 = R["stone"][3], R["stone"][4], R["stone"][5]  # pale grey classroom dust
    KN3 = R["kinari"][3]
    S1, S2, S3, S4 = R["steel"][1], R["steel"][2], R["steel"][3], R["steel"][4]
    C2, C3, C4 = R["cha"][2], R["cha"][3], R["cha"][4]          # oxidized pipe rust
    B2, B3 = R["brick"][2], R["brick"][3]
    K0, K1 = R["kuro"][0], R["kuro"][1]
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid: list[list[RGBA]] = [
        # y=0..2: top breathing room
        [_,  _,  _,  _,  _,   _,   _,   _,   _,   _,   _,   _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,   _,   _,   _,   _,   _,   _,   _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,   _,   _,   _,   _,   _,   _,   _,  _,  _,  _,  _],
        # y=3: rounded north-facing front edge of dusty wooden seat pan
        [_,  _,  _,  _,  _,   W2,  ST3, W3,  W3,  W2,  _,   _,  _,  _,  _,  _],
        # y=4: dusty wooden seat pan top plane jutting north (dust film on left-center)
        [_,  _,  _,  _,  W2,  ST5, KN3, ST4, CD4, W4,  W3,  W2, _,  _,  _,  _],
        # y=5: mid wooden seat pan just north of the south backrest
        [_,  _,  _,  _,  W2,  ST4, CD4, W4,  ST3, W3,  W3,  W1, _,  _,  _,  _],
        # y=6: 3/4 top edge of south wooden backrest (남쪽 등받이 뒤판) w/ dust patch
        [_,  _,  _,  W2, CD5, ST5, CD5, CD4, ST4, CD4, W4,  W2, DW1, _, _,  _],
        # y=7: backrest rear plywood face + vertical steel pipe mounting straps at x=5, 10
        [_,  _,  _,  W2, W3,  S4,  CD3, W3,  W3,  W2,  S3,  W2, DW2, _, _,  _],
        # y=8: lower backrest rear face w/ rusted pipe rivets + front splayed legs starting
        [_,  _,  _,  S2, DW2, C3,  W2,  DW2, W2,  DW2, C2,  DW2, S1, _, _,  _],
        # y=9: open gap under backrest showing rear seat rim + 4 pipe legs (front x=3,12; rear x=4,11)
        [_,  _,  _,  C3, S3,  W2,  CD3, W2,  W2,  DW2, DW1, C3, B2, _,  _,  _],
        # y=10: front legs lower shaft + steel under-seat frame bar (x=4..11)
        [_,  _,  _,  S1, S3,  S2,  K1,  C2,  S1,  K1,  C2,  S2, C2, _,  _,  _],
        # y=11: front (north) pipe legs touch floor at x=3, 12 + rear rusted pipe legs descend
        [_,  _,  _,  K1, C4,  I1,  _,   _,   _,   _,   I1,  C3, K0, I1, _,  _],
        # y=12: rear pipe legs w/ orange-brown rust + horizontal steel stretcher bar (x=5..10)
        [_,  _,  _,  _,  B3,  S2,  C3,  S2,  S1,  C2,  K1,  S1, _,  _,  _,  _],
        # y=13: lower rear rusted steel pipe legs
        [_,  _,  _,  _,  S2,  _,   _,   _,   _,   _,   _,   C2, I1, _,  _,  _],
        # y=14: rear rubber leg caps touching floor + contact shadows
        [_,  _,  _,  _,  K1,  I0,  _,   _,   _,   _,   _,   K0, I0, _,  _,  _],
        # y=15: subtle ground shadow toe
        [_,  _,  _,  _,  I1,  I1,  _,   _,   _,   _,   _,   I1, I1, _,  _,  _],
    ]
    return render_grid("jp-ogv2-in-as-music-chair-n.png", grid)


# =============================================================================
# 5. jp-ogv2-in-as-podium-broken.png (16x16) - 부서진 교탁
#    Broken wooden teacher's lectern: top plank cracked in half with the right
#    side slumped downward, jagged hole smashed into the front panel, pale dust,
#    damp olive mold, and split wood grain.
# =============================================================================
def gen_podium_broken() -> Path:
    W1, W2, W3, W4 = R["wood"][1], R["wood"][2], R["wood"][3], R["wood"][4]
    DW0, DW1, DW2 = R["darkwood"][0], R["darkwood"][1], R["darkwood"][2]
    CD3, CD4, CD5, CD6 = R["cedar"][3], R["cedar"][4], R["cedar"][5], R["cedar"][6]
    ST3, ST4, ST5 = R["stone"][3], R["stone"][4], R["stone"][5]
    KN3 = R["kinari"][3]
    MO1, MO2, MO3 = R["moss"][1], R["moss"][2], R["moss"][3]
    FL1 = R["foliage"][1]
    K0 = R["kuro"][0]
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid: list[list[RGBA]] = [
        # y=0..1: top breathing room
        [_,  _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,  _],
        [_,  _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,  _],
        # y=2: raised book-stop back rim of the standing left half (x=1..7)
        [_,  W2,  CD4, ST4, CD4, CD3, W3,  W2,  _,   _,   _,   _,   _,   _,   _,  _],
        # y=3: standing left desktop w/ pale dust + jagged fracture edge at x=7
        [_,  CD4, ST5, KN3, ST4, CD4, W4,  CD5, _,   _,   _,   _,   _,   _,   _,  _],
        # y=4: standing left desktop w/ mold fleck (x=5) | dropped right half starts at x=8..10
        [_,  CD5, ST4, CD4, W4,  MO3, CD4, W1,  DW0, CD3, W2,  _,   _,   _,   _,  _],
        # y=5: standing left desktop splinter tooth (x=7) | slumped right desktop sloping down
        [_,  CD5, CD5, W4,  CD4, MO2, W4,  CD5, DW0, CD4, W4,  ST3, W2,  _,   _,  _],
        # y=6: crisp sunlit front lip of left half (x=1..7) | slumped right top plane (x=8..13)
        [_,  W3,  CD6, CD6, ST4, CD5, CD4, CD5, W1,  W4,  CD4, MO2, W3,  W2,  _,  _],
        # y=7: under-lip shadow on left (x=2..7) | front lip of slumped right starts sloping down
        [_,  _,   DW1, DW1, DW1, DW1, DW1, DW0, CD5, CD4, W3,  MO3, W3,  W2,  DW1, _],
        # y=8: left front panel w/ vertical split crack (x=8) | slumped right front lip continues
        [_,  _,   W2,  W4,  W3,  CD3, W3,  DW0, DW1, DW1, CD4, CD4, W3,  W2,  DW1, _],
        # y=9: front panel smashed hole top (x=5..8) | lowest slumped right corner lip (x=12..14)
        [_,  _,   W2,  W3,  W3,  CD4, DW0, K0,  DW0, W3,  DW1, DW1, CD3, W3,  DW1, I1],
        # y=10: deep dark hollow inside smashed front hole (x=5..8) + splintered rim (x=9)
        [_,  _,   W2,  W3,  CD4, DW0, K0,  K0,  DW0, CD4, W3,  W2,  DW1, W2,  I0, I1],
        # y=11: damp mold creeping on lower-left + smashed hole bottom hollow + cracked right wood
        [_,  _,   W2,  MO2, W3,  DW0, K0,  DW0, CD4, W3,  DW1, W2,  MO2, DW2, I0, I1],
        # y=12: sunlit splintered lower rim of hole (x=5..8) + olive mold clusters on base
        [_,  _,   DW2, MO3, FL1, CD4, CD4, W4,  CD3, W2,  W2,  MO3, MO1, DW1, I0, _],
        # y=13: weathered wooden base plinth resting on classroom floor
        [_,  _,   DW1, MO1, DW2, W2,  W2,  DW2, DW1, DW2, DW1, FL1, DW1, DW1, I0, _],
        # y=14: grounded contact shadow + tiny fallen wood splinter at x=10
        [_,  _,   _,   I0,  I0,  I0,  I0,  I0,  I0,  I0,  CD3, I0,  I0,  I0,  I1, _],
        # y=15
        [_,  _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,  _],
    ]
    return render_grid("jp-ogv2-in-as-podium-broken.png", grid)


# =============================================================================
# 6. jp-ogv2-in-as-puddle.png (16x16) - 빗물 웅덩이
#    Flush floor rainwater puddle from a leaking ceiling: dark soaked outer
#    perimeter, calm dark slate-blue water body, and a crisp streak of reflected
#    classroom window light (zero noisy checkerboard dithering).
# =============================================================================
def gen_puddle() -> Path:
    GL0, GL1, GL2, GL3, GL4, GL5, GL6 = (
        R["glass"][0],
        R["glass"][1],
        R["glass"][2],
        R["glass"][3],
        R["glass"][4],
        R["glass"][5],
        R["glass"][6],
    )
    TL0, TL1, TL2 = R["tile"][0], R["tile"][1], R["tile"][2]
    K1 = R["kuro"][1]
    _ = CLEAR

    grid: list[list[RGBA]] = [
        # y=0..2: empty margin
        [_,  _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,  _],
        [_,  _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,  _],
        [_,  _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,  _],
        # y=3: soaked north puddle crest + tiny ceiling-drip splash droplet at x=12..13
        [_,  _,   _,   _,   _,   K1,  TL0, GL0, TL0, K1,  _,   _,   TL0, GL3, _,  _],
        # y=4: dark wet outer rim & deep upper rainwater
        [_,  _,   _,   K1,  TL0, GL1, GL1, GL1, GL1, TL0, TL0, K1,  _,   _,   _,  _],
        # y=5: deep water transitioning into upper glow of reflected window light
        [_,  _,   TL0, GL0, GL1, GL2, GL3, GL4, GL2, GL1, GL1, TL0, K1,  _,   _,  _],
        # y=6: crisp bright window-light reflection streak (창빛 한 줄) across dark water
        [_,  K1,  GL0, GL1, GL3, GL5, GL6, GL6, GL4, GL2, TL1, GL1, GL0, K1,  _,  _],
        # y=7: lower band of angled window reflection w/ subtle mullion break at x=7
        [_,  TL0, GL1, GL2, GL2, GL4, GL5, GL3, GL5, GL4, GL2, TL1, GL1, GL0, K1, _],
        # y=8: calm dark indoor water + subtle ceiling-drip ripple glint at x=10..11
        [_,  GL0, GL1, TL1, GL2, GL2, TL2, GL2, GL3, GL2, GL3, GL4, GL1, GL0, _,  _],
        # y=9: gently pinched natural puddle waist + lower drip ring
        [_,  K1,  GL0, GL1, TL1, TL1, GL2, TL2, TL1, GL2, GL3, GL2, TL1, GL0, K1, _],
        # y=10: lower dark water swell
        [_,  _,   TL0, GL0, GL1, TL1, TL1, GL2, TL1, TL1, GL1, GL1, GL0, TL0, _,  _],
        # y=11: dark wet soaked southern rim (가장자리는 젖어 짙다)
        [_,  _,   _,   K1,  GL0, GL0, GL1, GL1, GL1, GL0, GL0, TL0, K1,  _,   _,  _],
        # y=12: south wet edge + tiny droplet on bottom-left at x=2..3
        [_,  _,   K1,  TL2, _,   K1,  TL0, GL0, GL0, TL0, K1,  _,   _,   _,   _,  _],
        # y=13..15: empty margin
        [_,  _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,  _],
        [_,  _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,  _],
        [_,  _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,  _],
    ]
    return render_grid("jp-ogv2-in-as-puddle.png", grid)


def main() -> None:
    outputs = [
        gen_exit_light(),
        gen_floor_hole(),
        gen_item_diary(),
        gen_music_chair_n(),
        gen_podium_broken(),
        gen_puddle(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
