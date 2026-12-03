"""Standalone diverse RPG wall styles for building-kit (wall-styles-v2, Round 2 VQA fixes).

Draws 8 distinct 80x32 (l/m/w/d/r each 16x32, 100% opaque, binary alpha, zero #000000)
architectural wall sets strictly locked to theme palette ramps & tones only:
  1. wall.brick.red         -> cand_wall_brick_red(pal_fk)         [fantasy-kingdom] (1F + 10px guild door)
  2. wall.brick.red.upper   -> cand_wall_brick_red_upper(pal_fk)   [fantasy-kingdom] (2F flush brickwork)
  3. wall.brick.clock       -> cand_wall_brick_clock(pal_fk)       [fantasy-kingdom] (3F 2-col 12x12 clocktower)
  4. wall.tudor.dark        -> cand_wall_tudor_dark(pal_fk)        [fantasy-kingdom] (dark-oak jetty sill molding)
  5. wall.timber.fort       -> cand_wall_timber_fort(pal_fk)       [fantasy-kingdom] (1F continuous hoarding + door below)
  6. wall.timber.hoard      -> cand_wall_timber_hoard(pal_fk)      [fantasy-kingdom] (2F/3F timber hoarding + corbels on ashlar)
  7. wall.ruin.mossy        -> cand_wall_ruin_mossy(pal_bn)        [beodeul-noble]   (1F mossy megalithic stone)
  8. wall.ruin.mossy.upper  -> cand_wall_ruin_mossy_upper(pal_bn)  [beodeul-noble]   (2F flush mossy megalithic stone)
"""
import os
import sys

_BK_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', 'src', 'harnesses', 'building-kit')
)
if _BK_DIR not in sys.path:
    sys.path.insert(0, _BK_DIR)

import dot

ROUND = 'wall-styles-v2-diverse'
WAVE = 'wall'


def _wall_schema(item_id, title, brief, extra_ramps):
    return {
        'id': item_id,
        'wave': 'wall',
        'kind': 'set',
        'title': title,
        'size': [5, 2],
        'layer': 'lower',
        'walk': 'X 막힘 · 문 칸만 o',
        'brief': brief,
        'extraRamps': list(extra_ramps),
        'pieces': [
            {'id': 'l', 'role': 'l', 'title': '왼끝', 'at': [0, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'm', 'role': 'm', 'title': '가운데(반복)', 'at': [1, 0], 'size': [1, 2], 'kind': 'wall', 'tileable': 'x'},
            {'id': 'w', 'role': 'w', 'title': '창 칸', 'at': [2, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'd', 'role': 'd', 'title': '문 칸', 'at': [3, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'r', 'role': 'r', 'title': '오른끝', 'at': [4, 0], 'size': [1, 2], 'kind': 'wall'},
        ],
        'joins': [
            ['l', 'm', 'x'],
            ['m', 'm', 'x'],
            ['m', 'w', 'x'],
            ['w', 'm', 'x'],
            ['m', 'd', 'x'],
            ['d', 'm', 'x'],
            ['w', 'd', 'x'],
            ['d', 'w', 'x'],
            ['l', 'w', 'x'],
            ['w', 'r', 'x'],
            ['m', 'r', 'x'],
            ['l', 'd', 'x'],
            ['d', 'r', 'x'],
            ['l', 'r', 'x'],
        ],
    }


def _color(pal_dict, ramp, tone):
    r = pal_dict['ramps'][ramp]
    if tone < 0:
        tone = len(r) + tone
    return dot.hx(r[min(tone, len(r) - 1)])


def _leg(pal, theme, **kw):
    p = pal if isinstance(pal, dict) and 'ramps' in pal else dot.palette(theme)
    return {k: _color(p, ramp, tone) for k, (ramp, tone) in kw.items()}


def _compose(l_rows, m_rows, w_rows, d_rows, r_rows, leg):
    if not (len(l_rows) == len(m_rows) == len(w_rows) == len(d_rows) == len(r_rows) == 32):
        raise ValueError('Each wall piece must have exactly 32 rows')
    rows = []
    for y in range(32):
        parts = (l_rows[y], m_rows[y], w_rows[y], d_rows[y], r_rows[y])
        for idx, part in enumerate(parts):
            if len(part) != 16:
                raise ValueError(f'Piece {idx} row {y} has length {len(part)} != 16: {part!r}')
        rows.append(''.join(parts))
    return dot.grid(rows, leg).img()


# =============================================================================
# Shared Red-Brick Palette Legend & Base Rows (fantasy-kingdom)
# =============================================================================
def _brick_leg(pal_fk=None):
    return _leg(
        pal_fk,
        'fantasy-kingdom',
        m=('wood', 1),     # #452a17 deep warm eave/mortar shadow
        p=('roof', 0),     # #582840 deep plum-brown brick mortar
        r=('roof', 1),     # #863736 rich crimson-terracotta brick body
        o=('roof', 2),     # #9b5d2b warm russet-terracotta mid-lit brick / shaded gilt
        t=('roof', 3),     # #c97a33 sunlit terracotta brick edge / burnished gold bezel
        G=('roof', 4),     # #f0df97 bright sunlit gold clock bezel highlight
        c=('wood', 4),     # #9a5d39 warm clay brick tonal variation
        W=('stone', 5),    # #dee0dd sunlit pale dressed limestone highlight
        L=('stone', 4),    # #c4c6c3 pale dressed limestone face
        A=('ashlar', 5),   # #a8aaa7 mid-pale limestone
        S=('stone', 3),    # #929491 shaded limestone bevel
        D=('stone', 2),    # #5a5b62 dark stone joint / outer quoin edge
        K=('stone', 0),    # #37383c grounded dark stone base (1F only)
        z=('slate', 0),    # #201e45 deep indigo glass recess
        b=('slate', 1),    # #2e2b66 dark indigo window glass
        v=('slate', 2),    # #5650b5 mid indigo-sky reflection
        g=('slate', 3),    # #cbc6e5 crisp pale sky pane glint
        f=('plaster', 4),  # #f7fdff bright ivory clock dial / specular pane catchlight
        P=('plaster', 3),  # #ecd6c6 warm cream inner dial shade
        q=('plaster', 2),  # #c8b5a8 Roman hour tick / inner bezel shade
        w=('wood', 2),     # #5e3a1c shaded oak door/mullion stile
        u=('wood', 3),     # #744c2a warm oak door panel
        y=('wood', 5),     # #a26e36 sunlit oak bevel
        H=('iron', 0),     # #14121f crisp wrought-iron clock hands (10:10)
        i=('iron', 3),     # #646874 dark iron lockplate
        I=('iron', 5),     # #a8aeb0 bright iron ring handle
    )


_BRICK_L_TOP26 = (
    'mmmmmmmmmmmmmmmm',  # 00 under-eave shadow
    'DSSSSSDppppppppp',  # 01 eave shadow over long top quoin & brick
    'DWWWWLSptttooooo',  # 02 Q0 long limestone quoin (x=0..6, y=2..7)
    'DWLLLLSpooorrrrr',  # 03
    'DWLLLLAppppppppp',  # 04
    'DWLLLLAptttccooo',  # 05
    'DLLAAASpccrrrrrr',  # 06
    'DSSSSSDppppppppp',  # 07
    'DWWLSpttooorptto',  # 08 Q1 short limestone quoin (x=0..4, y=8..13)
    'DWLLSpoorrrrporr',  # 09
    'DWLLAppppppppppp',  # 10
    'DWLASptttooorptt',  # 11
    'DLAASpooorrrrpoo',  # 12
    'DSSSDppppppppppp',  # 13
    'DWWWWLSptttccooo',  # 14 Q2 long limestone quoin (x=0..6, y=14..19)
    'DWLLLLSpccrrrrrr',  # 15
    'DWLLLLAppppppppp',  # 16
    'DWLLLLAptttooooo',  # 17
    'DLLAAASpooorrrrr',  # 18
    'DSSSSSDppppppppp',  # 19
    'DWWLSpttccorptto',  # 20 Q3 short limestone quoin (x=0..4, y=20..25)
    'DWLLSpccrrrrporr',  # 21
    'DWLLAppppppppppp',  # 22
    'DWLASptttooorptt',  # 23
    'DLAASpooorrrrpoo',  # 24
    'DSSSDppppppppppp',  # 25
)

_BRICK_M_TOP26 = (
    'mmmmmmmmmmmmmmmm',  # 00
    'pppppmpppppppmpp',  # 01
    'optttooorptttooo',  # 02 C0 even (mortar x=1, 9)
    'rpooorrrrpooorrr',  # 03
    'pppppppppppppppp',  # 04
    'oorptttccorpttto',  # 05 C1 odd  (mortar x=5, 13)
    'rrrpoocrrrrpooor',  # 06
    'pppppppppppppppp',  # 07
    'opttccoorptttooo',  # 08 C2 even
    'rpccrrrrrpooorrr',  # 09
    'pppppppppppppppp',  # 10
    'oorptttooorptttc',  # 11 C3 odd
    'rrrpooorrrrpoocr',  # 12
    'pppppppppppppppp',  # 13
    'optttooorptttcco',  # 14 C4 even
    'rpooorrrrpoocrrr',  # 15
    'pppppppppppppppp',  # 16
    'oorpttccoorpttto',  # 17 C5 odd
    'rrrpoocrrrrpooor',  # 18
    'pppppppppppppppp',  # 19
    'optttooorptttooo',  # 20 C6 even
    'rpooorrrrpooorrr',  # 21
    'pppppppppppppppp',  # 22
    'oorptttccorpttto',  # 23 C7 odd
    'rrrpoocrrrrpooor',  # 24
    'pppppppppppppppp',  # 25
)

_BRICK_W_TOP26 = (
    'mmmmmmmmmmmmmmmm',  # 00
    'pppppmpppppppmpp',  # 01
    'optttoWWLWtttooo',  # 02 raised central limestone keystone cap
    'rpWWWWWWWWWWLSrr',  # 03 wide pale dressed stone lintel top (x=2..13)
    'ppWLLLLSLLLLASpp',  # 04 pale stone lintel face (x=2..13)
    'oorWLzzzzzzASpto',  # 05 stone jambs (x=3..4, 11..12) + top glass recess
    'rrrWLzfgwmfbASor',  # 06 4-pane window with crisp central oak mullion (x=8..9) & sky glint
    'pppWLzgbwmfbASpp',  # 07
    'optWLzbvwmvbASoo',  # 08
    'rrpWLzbbwmbbASrr',  # 09
    'pppWLuuuuuuuASpp',  # 10 horizontal warm oak sash transom
    'oorWLmmmmmmmASto',  # 11 sash shadow
    'rrrWLzzbwmzbASor',  # 12 lower twin indigo panes
    'pppWLzfgwmgbASpp',  # 13 crisp lower pane sky-reflection glint
    'optWLzgvwmvbASoo',  # 14
    'rrpWLzbbwmbbASrr',  # 15
    'pppWLzzzzzzzASpp',  # 16 inner sill recess
    'ooWWWWWWWWWWWWto',  # 17 projecting pale limestone sill top lip (x=2..13)
    'rrLLLLLLAAAAASor',  # 18 projecting stone sill front face (x=2..13)
    'ppmmmmmmmmmmmmpp',  # 19 crisp cast shadow under stone sill
    'optttooorptttooo',  # 20 running-bond brick resumes cleanly below sill
    'rpooorrrrpooorrr',  # 21
    'pppppppppppppppp',  # 22
    'oorptttccorpttto',  # 23
    'rrrpoocrrrrpooor',  # 24
    'pppppppppppppppp',  # 25
)

# 10px wide double-leaf oak guild door (local x=3..12 -> sheet x=51..60)
# framed by clean continuous 2px dressed limestone jamb piers (x=1..2 'WL' & x=13..14 'AS')
_BRICK_D_TOP26 = (
    'mmmmmmmmmmmmmmmm',  # 00
    'pppppmpppppppmpp',  # 01
    'optttWWWWWWLttoo',  # 02 raised central dressed limestone keystone
    'rWWWWWWWWWWWWLSr',  # 03 clean full-span dressed limestone entablature cap (x=1..14)
    'pWLLLLSSLLLLLASp',  # 04 dressed stone lintel face + central keystone bevel
    'oWLmmmmmmmmmmASo',  # 05 deep lintel soffit shadow over 10px double door (x=3..12)
    'rWLwyyyywyyymASr',  # 06 10px double-leaf oak guild door top rail (x=3..12 = sheet 51..60)
    'pWLwymmmwymmmASp',  # 07 upper coffer top shadow; clean vertical stone piers WL / AS
    'oWLwyuuwyuuwmASo',  # 08 twin paneled oak leaves (left x=3..7, right x=8..12)
    'rWLwyuuwyuuwmASr',  # 09
    'pSDwyuuwyuuwmSDp',  # 10 clean ashlar pier bed joint (SD) — zero jagged quoin teeth!
    'oWLwwwwwwwwmmASo',  # 11 upper panel bottom bevel
    'rWLwyyyywyyymASr',  # 12 mid lock-rail sunlit top edge
    'pWLwyuuwyuuwmASp',  # 13 mid lock-rail body
    'oWLwyuiIyiIwmASo',  # 14 twin wrought-iron lockplates & gleaming ring handles
    'rWLwyuiIyiIwmASr',  # 15 2px vertical ring handles (zero lone 1px noise)
    'pWLwwwwwwwwmmASp',  # 16 mid lock-rail bottom shadow
    'oWLwyyyywyyymASo',  # 17 lower panel top rail
    'rSDwymmmwymmmSDr',  # 18 clean ashlar pier bed joint (SD)
    'pWLwyuuwyuuwmASp',  # 19 lower recessed oak panels
    'oWLwyuuwyuuwmASo',  # 20
    'rWLwyuuwyuuwmASr',  # 21
    'pWLwyuuwyuuwmASp',  # 22
    'oWLwyuuwyuuwmASo',  # 23
    'rWLwyyyywyyymASr',  # 24 bottom kick-rail bevel
    'pWLwwwwwwwwmmASp',  # 25 heavy oak kickplate
)

_BRICK_R_TOP26 = (
    'mmmmmmmmmmmmmmmm',  # 00
    'pppppppppDSSSSSD',  # 01
    'optttooorpWLLLLD',  # 02 Q0 long right limestone quoin (x=9..15, y=2..7)
    'rpooorrrrpWLLLAD',  # 03
    'ppppppppppLAAAAD',  # 04
    'oorpttccopLAAASD',  # 05
    'rrrpoocrrpAAAASD',  # 06
    'pppppppppDSSSSSD',  # 07
    'optttooorptpWLLD',  # 08 Q1 short right limestone quoin (x=11..15, y=8..13)
    'rpooorrrrpopWLAD',  # 09
    'ppppppppppppLAAD',  # 10
    'oorptttccorpLASD',  # 11
    'rrrpoocrrrrpAASD',  # 12
    'pppppppppppDSSSD',  # 13
    'optttooorpWLLLLD',  # 14 Q2 long right limestone quoin (x=9..15, y=14..19)
    'rpooorrrrpWLLLAD',  # 15
    'ppppppppppLAAAAD',  # 16
    'oorptttoopLAAASD',  # 17
    'rrrpooorrpAAAASD',  # 18
    'pppppppppDSSSSSD',  # 19
    'opttccoorptpWLLD',  # 20 Q3 short right limestone quoin (x=11..15, y=20..25)
    'rpccrrrrrpopWLAD',  # 21
    'ppppppppppppLAAD',  # 22
    'oorptttooorpLASD',  # 23
    'rrrpooorrrrpAASD',  # 24
    'pppppppppppDSSSD',  # 25
)


# =============================================================================
# 1. wall.brick.red — 붉은 벽돌 상가·길드벽 1F (Red-Brick Merchant & Guild)
# =============================================================================
def cand_wall_brick_red(pal_fk=None):
    leg = _brick_leg(pal_fk)

    l_rows = _BRICK_L_TOP26 + (
        'DWWWWWWLWWWWLWWW',  # 26 pale dressed limestone plinth cap
        'DWLLLLLSLLLLSLLL',  # 27 corner plinth pier + ashlar base
        'DWLLAAASLLAASLAA',  # 28
        'DSSSSSSDSSSSDSSS',  # 29
        'DDDDDDDDDDDDDDDD',  # 30
        'KKKKKKKKKKKKKKKK',  # 31 grounded dark stone base
    )
    m_rows = _BRICK_M_TOP26 + (
        'WWWWLWWWWWWWLWWW',  # 26 continuous limestone plinth cap
        'LLLLSLLLLLLLSLLL',  # 27
        'LAAASLLAAAAASLAA',  # 28
        'SSSSDSSSSSSSDSSS',  # 29
        'DDDDDDDDDDDDDDDD',  # 30
        'KKKKKKKKKKKKKKKK',  # 31
    )
    w_rows = _BRICK_W_TOP26 + (
        'WWWWLWWWWWWWLWWW',  # 26 plinth aligns seamlessly
        'LLLLSLLLLLLLSLLL',  # 27
        'LAAASLLAAAAASLAA',  # 28
        'SSSSDSSSSSSSDSSS',  # 29
        'DDDDDDDDDDDDDDDD',  # 30
        'KKKKKKKKKKKKKKKK',  # 31
    )
    d_rows = _BRICK_D_TOP26 + (
        'WWLmmmmmmmmmmSWW',  # 26 10px recessed threshold shadow under guild double door
        'LLWWWWWWWWWWWWLL',  # 27 wide pale limestone entrance step tread
        'LALLLLLLLLLLASAA',  # 28 step front face
        'SSDSSSSSSSSSSDSS',  # 29 lower step riser
        'DDDDDDDDDDDDDDDD',  # 30
        'KKKKKKKKKKKKKKKK',  # 31
    )
    r_rows = _BRICK_R_TOP26 + (
        'WWWWLWWWWLWWWWWD',  # 26 limestone plinth cap
        'LLLLSLLLLSWLLLLD',  # 27 right corner plinth pier
        'LAAASLLAASLAAAAD',  # 28
        'SSSSDSSSSDSSSSSD',  # 29
        'DDDDDDDDDDDDDDDD',  # 30
        'KKKKKKKKKKKKKKKK',  # 31
    )
    return _compose(l_rows, m_rows, w_rows, d_rows, r_rows, leg)


# =============================================================================
# 2. wall.brick.red.upper — 붉은 벽돌 상층벽 2F (Flush Upper Brickwork, Zero Plinth)
# =============================================================================
def _brick_upper_parts():
    # y=26..31 continues staggered running-bond red brick courses C8 (even) & C9 (odd)
    # plus Q4 long corner quoins on l/r, with ZERO stone plinth and ZERO #37383c ground crease!
    l_bot6 = (
        'DWWWWLSptttccooo',  # 26 Q4 long limestone corner quoin (x=0..6) + C8 even brick
        'DWLLLLSpccrrrrrr',  # 27
        'DWLLLLAppppppppp',  # 28
        'DWLLLLAptttooooo',  # 29 C9 odd brick
        'DLLAAASpooorrrrr',  # 30
        'DSSSSSDppppppppp',  # 31 flush mortar bottom
    )
    m_bot6 = (
        'opttccoorptttooo',  # 26 C8 even brick course (mortar x=1, 9)
        'rpccrrrrrpooorrr',  # 27
        'pppppppppppppppp',  # 28
        'oorptttooorptttc',  # 29 C9 odd brick course  (mortar x=5, 13)
        'rrrpooorrrrpoocr',  # 30
        'pppppppppppppppp',  # 31 flush mortar bottom
    )
    r_bot6 = (
        'optttooorpWLLLLD',  # 26 C8 even brick + Q4 long right corner quoin (x=9..15)
        'rpooorrrrpWLLLAD',  # 27
        'ppppppppppLAAAAD',  # 28
        'oorpttccopLAAASD',  # 29 C9 odd brick
        'rrrpoocrrpAAAASD',  # 30
        'pppppppppDSSSSSD',  # 31
    )
    # Upper-storey door piece finishes on a slim projecting limestone sill at y=23..25
    # above continuous flush red brickwork at y=26..31.
    d_upper = _BRICK_D_TOP26[:23] + (
        'oWWWWWWWWWWWWWWo',  # 23 slim upper-storey limestone sill lip (x=1..14)
        'rLLLLLLLLAAAAASr',  # 24 stone sill front face
        'pmmmmmmmmmmmmmmp',  # 25 crisp sill shadow onto flush brickwork
    ) + m_bot6
    # Keep outer limestone corner quoins cool stone ('DSSSSSD') on row 0 (no dark-brown notch on white quoins,
    # while keeping roof-eave A5 vertical seam contrast smoothly below threshold)!
    l_upper_top = ('DSSSSSDmmmmmmmmm',) + _BRICK_L_TOP26[1:]
    r_upper_top = ('mmmmmmmmmDSSSSSD',) + _BRICK_R_TOP26[1:]
    return (
        l_upper_top + l_bot6,
        _BRICK_M_TOP26 + m_bot6,
        _BRICK_W_TOP26 + m_bot6,
        d_upper,
        r_upper_top + r_bot6,
    )


def cand_wall_brick_red_upper(pal_fk=None):
    leg = _brick_leg(pal_fk)
    l_rows, m_rows, w_rows, d_rows, r_rows = _brick_upper_parts()
    return _compose(l_rows, m_rows, w_rows, d_rows, r_rows, leg)


# =============================================================================
# 3. wall.brick.clock — 벽돌 시계탑 상단벽 3F (2-Col 12x12 Gilded Town-Hall Clock)
# =============================================================================
def cand_wall_brick_clock(pal_fk=None):
    leg = _brick_leg(pal_fk)
    l_base, m_rows, w_rows, d_rows, r_base = _brick_upper_parts()

    # Iconic 12x12 circular gilded-and-ivory RPG town-hall clock face centered across L|R seam:
    # Spans l[x=10..15, y=7..18] (left 6px) + r[x=0..5, y=7..18] (right 6px).
    # - 8-way symmetric 12x12 circle (4-8-10-10-12-12-12-12-10-10-8-4)
    # - Sunlit gold (#f0df97 'G'), burnished gold (#c97a33 't'), shaded antique bronze-gilt (#9b5d2b 'o') bezel
    # - Crisp #f7fdff ('f') ivory dial + #ecd6c6 ('P') lower-right depth + #c8b5a8 ('q') cardinal ticks
    # - #14121f ('H') wrought-iron clock hands set at 10:10 (4-connected so 0 lone pixels!)
    clock_l = (
        'pppGGG',  # y=07 (cx=0..5): top gilt bezel crown
        'ppGGtt',  # y=08: sunlit gold bezel ring
        'pGtffq',  # y=09: ivory dial #f7fdff + 12-o'clock tick
        'pGffff',  # y=10: open upper-left ivory dial
        'GffHHf',  # y=11: 10-o'clock short hour hand tip (#14121f)
        'GqffHH',  # y=12: 9-o'clock tick + hour hand shaft into center
        'GqfffG',  # y=13: 9-o'clock tick + gilded center arbor pin
        'Gfffff',  # y=14: clean open lower-left ivory dial
        'pGffff',  # y=15: open ivory dial
        'ptPffq',  # y=16: warm cream inner rim + 6-o'clock tick
        'ppttoo',  # y=17: burnished lower-left gilt bezel
        'pppooo',  # y=18: shaded antique bronze-gold bottom bezel
    )
    clock_r = (
        'ttpppp',  # y=07 (cx=6..11): top-right gilt bezel crown
        'ttttpp',  # y=08: burnished gold bezel ring
        'qffftp',  # y=09: 12-o'clock tick + ivory dial #f7fdff
        'ffHHtp',  # y=10: 2-o'clock (:10) long minute hand tip (#14121f)
        'fHHffo',  # y=11: minute hand shaft stepping to upper right
        'HHffqo',  # y=12: minute hand root + 3-o'clock tick
        'tfffqo',  # y=13: gilded center arbor + 3-o'clock tick
        'ffffPo',  # y=14: ivory dial + warm cream shade
        'fffPop',  # y=15: ivory dial + cream rim
        'qfPPop',  # y=16: 6-o'clock tick + cream shade
        'ooooop',  # y=17: shaded bronze-gold bezel
        'oooppp',  # y=18: bottom bezel shadow
    )

    l_list = list(l_base)
    r_list = list(r_base)
    for idx, y in enumerate(range(7, 19)):
        l_list[y] = l_list[y][:10] + clock_l[idx]
        r_list[y] = clock_r[idx] + r_list[y][6:]

    return _compose(tuple(l_list), m_rows, w_rows, d_rows, tuple(r_list), leg)


# =============================================================================
# 4. wall.tudor.dark — 백회 흑목 튜더 장원벽 (High-Contrast Tudor & Jetty Molding)
# =============================================================================
def cand_wall_tudor_dark(pal_fk=None):
    leg = _leg(
        pal_fk,
        'fantasy-kingdom',
        W=('plaster', 4),  # #f7fdff bright crisp chalk-white limewash
        P=('plaster', 3),  # #ecd6c6 warm cream limewash
        S=('plaster', 2),  # #c8b5a8 crisp timber cast shadow on whitewash
        Q=('plaster', 0),  # #b1a094 deep under-eave plaster shade
        x=('timber', 0),   # #1e150a deepest dark-chocolate undercut/core (interior rows -> 0% edge ink)
        t=('timber', 1),   # #312210 heavy dark-chocolate oak
        o=('timber', 2),   # #452a17 dark oak body
        h=('timber', 4),   # #6f4725 sunlit carved oak bevel / jetty molding highlight
        p=('timber', 5),   # #885a26 warm oak peg / carved jetty boss highlight
        z=('slate', 0),    # #201e45 deep leaded glass shadow
        b=('slate', 1),    # #2e2b66 dark leaded casement glass
        g=('roof', 4),     # #f0df97 bright golden lantern-lit glass glint
        a=('roof', 3),     # #c97a33 warm amber lantern glow
        r=('roof', 2),     # #9b5d2b warm amber falloff
        l=('grass', 3),    # #7aa34c flower-box greenery accent
        i=('stone', 2),    # #5a5b62 wrought-iron strap / diamond leaded came
        I=('iron', 4),     # #848a92 wrought-iron strap highlight
    )

    # Zero river-cobble foundation! y=25..31 is a heavy dark-oak timber sill beam & carved
    # wooden jetty molding (#1e150a 'x', #312210 't', #452a17 'o', #6f4725 'h', #885a26 'p')
    # so 2F wall.tudor.dark seats cleanly onto band.trim or 1F stone/brick!
    l_rows = (
        'tttttttttttttttt',  # 00 heavy dark-oak top wall-plate shadow
        'thhhhhhhhhhhhhht',  # 01 sunlit top plate chamfer
        'toxxxxxxxxxxxxot',  # 02 deep dark-chocolate beam soffit (#1e150a interior)
        'tohoQQQQQQQQhtxt',  # 03 unbroken 45-deg upper corner brace
        'tohoSWWWWWWhtxSt',  # 04 crisp chalk-white limewash triangle
        'tohoSWWWWWhtxSWt',  # 05
        'tohoSWWWWhtxSWWt',  # 06
        'tohoSWWWhtxSWWWt',  # 07
        'tohoSWWhtxSWWWWt',  # 08
        'tohoSWhtxSWWWWWt',  # 09
        'tohoShtxSWWWWWPt',  # 10
        'tohohtxSWWWWWPPt',  # 11
        'tohotxSWWWWWPPPt',  # 12
        'tohoxSPPPPPPPPSt',  # 13 brace seats cleanly into corner post & mid-transom
        'thhhhhhhhhhhhhht',  # 14 bold mid-transom rail top highlight
        'toxxxxxxxxxxxxot',  # 15 deep chocolate mid-transom core
        'toooooooooooooot',  # 16 mid-transom lower edge
        'tohotxhSSSSSSSSt',  # 17 lower counter-diagonal brace
        'tohoStxhWWWWWWSt',  # 18
        'tohoSWtxhWWWWWSt',  # 19
        'tohoSWWtxhWWWWSt',  # 20
        'tohoSWWWtxhWWWSt',  # 21
        'tohoSWWPWtxhWWSt',  # 22
        'tohoSPPPPWtxhWSt',  # 23
        'tohoSPPPPPPPtxht',  # 24 seats cleanly into lower bay corner
        'thhhhhhhhhhhhhht',  # 25 sunlit chamfer of heavy dark-oak sill beam (#6f4725)
        'tohppohhhhhppoot',  # 26 heavy oak sill beam face with paired oak treenail pegs
        'toooooooooooooot',  # 27 solid dark-oak sill beam body (#452a17)
        'toxxxxxxxxxxxxot',  # 28 deep #1e150a carved jetty undercut shadow
        'tohhotxhhohthhoot'[:16],  # placeholder overridden cleanly below
        'tooottoooootooot',  # 30 carved lower jetty molding fillet (#452a17 / #312210)
        'tttttttttttttttt',  # 31 grounded dark-chocolate oak soffit (#312210)
    )
    l_rows = l_rows[:29] + ('tohhotxhhxtohhot',) + l_rows[30:]

    jetty_m_bot7 = (
        'ohhhhhhhhhhhhhht',  # 25 sunlit top chamfer of heavy dark-oak sill beam (#6f4725)
        'ohhppohhhhhppoht',  # 26 heavy oak sill beam with paired oak pegs (#885a26)
        'oooooooooooooooot'[:15] + 't',  # 27 solid dark-oak sill beam (#452a17)
        'oxxxxxxxxxxxxxxt',  # 28 deep #1e150a carved wooden jetty throat shadow
        'ohhotxhhohhxohht',  # 29 carved oak jetty brackets & dentil molding (#6f4725/#452a17/#1e150a)
        'oooottooooottoot',  # 30 lower oak jetty fascia molding (#452a17/#312210)
        'tttttttttttttttt',  # 31 dark-oak jetty base (#312210)
    )

    m_rows = (
        'tttttttttttttttt',  # 00
        'ohhhhhhhhhhhhhht',  # 01
        'oxxxxxxxxxxxxxxt',  # 02
        'oSQQQQhtxtQQQQSt',  # 03 upper chevron apex at center (x=6..9)
        'oSWWWhtxxxtWWWSt',  # 04 bold dark-chocolate chevron beams on chalk-white plaster
        'oSWhtxSWWtxhWWSt',  # 05
        'oShtxSWWWWtxhWSt',  # 06
        'ohtxSWWWWWWtxhSt',  # 07
        'otxSWWWWWWWWtxht',  # 08
        'oxSWWWWWWWWWWtxt',  # 09 chevron meets side bay posts seamlessly
        'oSWWWWWWWWWWWPSt',  # 10 dazzling chalk-white limewash field
        'oSWWWWWWWWWWPPSt',  # 11
        'oSWWWWWWWWWPPPSt',  # 12
        'oSPPPPPPPPPPPPSt',  # 13
        'ohhhhhhhhhhhhhht',  # 14 mid-transom rail
        'oxxxxxxxxxxxxxxt',  # 15
        'oooooooooooooooot'[:15] + 't',  # 16
        'oShtxSSSSSStxhSt',  # 17 lower bold St. Andrew's X-brace
        'oSWhtxWWWWtxhWSt',  # 18
        'oSWWhtxWWtxhWWSt',  # 19
        'oSWWWhtxxxhWWWSt',  # 20 crisp dark-chocolate X intersection
        'oSWWWtxxxhtWWWSt',  # 21
        'oSWWtxhWWhtxWWSt',  # 22
        'oSWtxhWPPWhtxWSt',  # 23
        'oStxhPPPPPPhtxSt',  # 24
    ) + jetty_m_bot7

    w_rows = (
        'tttttttttttttttt',  # 00
        'ohhhhhhhhhhhhhht',  # 01
        'oxxxxxxxxxxxxxxt',  # 02
        'oShhhhhhhhhhhhSt',  # 03 overhanging Tudor casement hood top
        'oStxxxxxxxxxxtSt',  # 04 deep overhanging timber brow
        'oSWtozzzzzzotWSt',  # 05 thick dark-oak casement surround (x=3..4, 11..12)
        'oSWtozibzibztWSt',  # 06 twin leaded diamond-pane casements divided by central mullion
        'oSWtozbizbiztWSt',  # 07 crisp diagonal diamond leaded cames ('i')
        'oSWtozibzibztWSt',  # 08
        'oSWtozbizbiztWSt',  # 09
        'oSWtozrizriztWSt',  # 10 warm golden lantern glow rising in lower diamond panes
        'oSWtozragagztWSt',  # 11 twin warm golden lantern-lit panes (#f0df97 + #c97a33)
        'oSWtozagzggatWSt',  # 12 bright golden lantern core
        'oSWtozragarztWSt',  # 13
        'ohhhozibzibzohht',  # 14 mid-transom meets outer window jambs cleanly
        'oxxxxzzzzzzzxxxt',  # 15 casement bottom frame rail
        'oooootoooooootot',  # 16
        'oSWllallllallWSt',  # 17 lush window-box greenery & warm blossoms on sill
        'oShhhhhhhhhhhhSt',  # 18 projecting dark-oak flower-box top rim
        'oStohppppppphtSt',  # 19 fluted oak flower-box front (#6f4725/#885a26)
        'oStxxxxxxxxxxtSt',  # 20 flower-box bottom moulding
        'oSWtxSSWWSSxtWSt',  # 21 carved oak corbel brackets under flower-box
        'oSWtoSWWWWStxWSt',  # 22
        'oSWPPSWWWWSPPWSt',  # 23
        'oSPPPPPPPPPPPPSt',  # 24
    ) + jetty_m_bot7

    d_rows = (
        'tttttttttttttttt',  # 00
        'ohhhhhhhhhhhhhht',  # 01
        'oxxxxxxxxxxxxxxt',  # 02
        'oSQQhhhhhhhhQQSt',  # 03 four-centred Tudor timber arch crown
        'oSWhtxxxxxxthWSt',  # 04 whitewash spandrels + carved dark-oak arch
        'oShtxoooooooxhSt',  # 05
        'oStoxohphphoxtSt',  # 06 arched studded heavy oak door head
        'oStoxophohpoxtSt',  # 07 vertical oak planks + dark studs
        'oStoxohphphoxtSt',  # 08
        'oStoxIiIiIioxtSt',  # 09 upper wrought-iron strap hinge (#848a92/#5a5b62)
        'oStoxiiiiiiixtSt',  # 10 iron hinge strap shadow
        'oStoxohphphoxtSt',  # 11
        'oStoxohphphoxtSt',  # 12
        'oStoxophohpoxtSt',  # 13
        'ohhhxohphphoxhht',  # 14 mid-transom joins heavy Tudor door jambs
        'oxxxxohphphoxxxt',  # 15
        'ooooxohphIioxtot',  # 16 wrought-iron latch ring on right (2px tall -> 0 lone px)
        'oStoxohphIioxtSt',  # 17
        'oStoxophohpoxtSt',  # 18
        'oStoxohphphoxtSt',  # 19
        'oStoxohphphoxtSt',  # 20
        'oStoxIiIiIioxtSt',  # 21 lower wrought-iron strap hinge
        'oStoxiiiiiiixtSt',  # 22
        'oStoxohphphoxtSt',  # 23
        'oStoxohphphoxtSt',  # 24
        'ohhhxoooooooxhht',  # 25 heavy oak threshold & sill rail
        'ohhhpppppppphhht',  # 26 worn sunlit oak threshold tread (#885a26/#6f4725)
        'oooooooooooooooot'[:15] + 't',  # 27 solid dark-oak sill beam (#452a17)
        'oxxxxxxxxxxxxxxt',  # 28 deep #1e150a carved jetty throat shadow
        'ohhotxhhhhxtohht',  # 29 carved oak jetty brackets framing threshold
        'ooootooooooootot',  # 30 lower oak jetty fascia molding
        'tttttttttttttttt',  # 31 dark-oak jetty base (#312210)
    )

    r_rows = (
        'tttttttttttttttt',  # 00
        'ohhhhhhhhhhhhhht',  # 01
        'oxxxxxxxxxxxxxot',  # 02
        'oxthQQQQQQQQohot',  # 03 mirror unbroken 45-deg upper corner brace
        'oStxhWWWWWWSohot',  # 04
        'oWStxhWWWWWSohot',  # 05
        'oWWStxhWWWWSohot',  # 06
        'oWWWStxhWWWSohot',  # 07
        'oWWWWStxhWWSohot',  # 08
        'oWWWWWStxhWSohot',  # 09
        'oPWWWWWStxhSohot',  # 10
        'oPPWWWWWStxhohot',  # 11
        'oPPPWWWWWStxohot',  # 12
        'oSPPPPPPPPSxohot',  # 13
        'ohhhhhhhhhhhhhht',  # 14
        'oxxxxxxxxxxxxxot',  # 15
        'oooooooooooooooot'[:15] + 't',  # 16
        'oSSSSSSSShtxohot',  # 17 mirror lower counter-diagonal brace
        'oSWWWWWWhtxSohot',  # 18
        'oSWWWWWhtxWSohot',  # 19
        'oSWWWWhtxWWSohot',  # 20
        'oSWWWhtxWWWSohot',  # 21
        'oSWWhtxWPWWSohot',  # 22
        'oSWhtxWPPPPSohot',  # 23
        'ohtxPPPPPPPSohot',  # 24
        'ohhhhhhhhhhhhhht',  # 25 sunlit top chamfer of heavy dark-oak sill beam
        'ohhppohhhhhppoot',  # 26 heavy oak sill beam with paired oak pegs
        'oooooooooooooooot'[:15] + 't',  # 27 solid dark-oak sill beam
        'oxxxxxxxxxxxxxot',  # 28 deep #1e150a carved jetty throat shadow
        'ohhotxhhxtohhoot',  # 29 carved oak corner jetty brackets
        'oooottoooootooot',  # 30 lower oak jetty fascia molding
        'tttttttttttttttt',  # 31 dark-oak jetty base
    )

    return _compose(l_rows, m_rows, w_rows, d_rows, r_rows, leg)


# =============================================================================
# 5. wall.timber.fort — 요새 목석 수비대 1층벽 (1F Continuous Hoarding & Cobble)
# =============================================================================
def cand_wall_timber_fort(pal_fk=None):
    leg = _leg(
        pal_fk,
        'fantasy-kingdom',
        t=('shingle', 0),  # #312210 deep oak plank groove / eave shadow
        o=('wood', 1),     # #452a17 shaded dark oak plank / beam underside
        w=('wood', 2),     # #5e3a1c mid dark oak plank
        p=('wood', 3),     # #744c2a sunlit oak plank / breastsummer face
        y=('wood', 5),     # #a26e36 sunlit horizontal breastsummer top bevel
        z=('iron', 0),     # #14121f deep loophole / peephole shadow (interior only)
        k=('stone', 0),    # #37383c dark iron edge / cobble base
        s=('stone', 2),    # #5a5b62 iron bar / stone bevel shade
        i=('iron', 3),     # #646874 horizontal iron strap body
        I=('iron', 4),     # #848a92 iron rivet / bar highlight
        H=('iron', 5),     # #a8aeb0 bright rivet glint
        d=('cobble', 0),   # #2b3934 deep river-cobble mortar crevice
        c=('cobble', 1),   # #595a5e shaded river cobble
        m=('cobble', 2),   # #616266 mid-dark river stone
        v=('cobble', 3),   # #767084 cool slate-grey boulder
        r=('cobble', 4),   # #928484 warm river stone
        n=('stone', 3),    # #929491 light-grey dressed stone / cobble
        L=('stone', 4),    # #c4c6c3 sunlit dressed stone lintel / pier crown
    )

    # Strictly 1F ground garrison wall:
    # - y=0..10: continuous upper dark-timber hoarding planking + iron rivet straps across ALL roles (including d!)
    # - y=10..12: continuous horizontal timber breastsummer beam across ALL roles (never chopped by d!)
    # - y=13..31: river-cobble garrison base (l/m/w/r) + iron-strapped guardroom door cleanly beneath the beam (d)!
    hoard_m_top13 = (
        'tttttttttttttttt',  # 00 dark hoarding eave shadow
        'oootoootoootooot',  # 01 under-eave timber shadow
        'wotpwotpwwotpwop',  # 02 4px vertical dark-oak planks (seamless x=15 'p' + x=0 'w')
        'iIiiiIiiiIiiiIii',  # 03 upper horizontal wrought-iron bolt strap
        'kkikkkikkkikkkik',  # 04 iron strap shadow
        'wotpwotpwwotpwop',  # 05 vertical dark-oak hoarding planking
        'wotpwotpwwotpwop',  # 06
        'wotpwotpwwotpwop',  # 07
        'iIiiiIiiiIiiiIii',  # 08 lower horizontal wrought-iron bolt strap
        'wotpwotpwwotpwop',  # 09 lower plank foot above breastsummer
        'yyyyyyyyyyyyyyyy',  # 10 continuous sunlit horizontal timber breastsummer top lip
        'pppppppppppppppp',  # 11 continuous heavy oak breastsummer beam face
        'oooooooooooooooot'[:15] + 'o',  # 12 breastsummer beam soffit edge
    )

    l_rows = (
        'tttttttttttttttt',  # 00
        'toooootoootoooto',  # 01
        'tpwwotpwotpwwotp',  # 02 heavy corner post (x=0..4) + vertical oak planks
        'tiIIiikiiIiiiIii',  # 03 upper iron corner bracket + strap
        'tkkkkkkkikkkikkk',  # 04
        'tpwwotpwotpwwotp',  # 05
        'tiHHiotpwotpwwop',  # 06 mid iron corner clasp on left post
        'tpwwotpwotpwwotp',  # 07
        'tiIIiikiiIiiiIii',  # 08 lower horizontal iron band
        'tpwwotpwotpwwotp',  # 09
        'tyyyyyyyyyyyyyyy',  # 10 continuous breastsummer top lip
        'tppppppppppppppp',  # 11 continuous breastsummer face
        'tooooooooooooooo',  # 12 breastsummer underside
        'dkkkkddddddddddd',  # 13 overhang shadow onto 1F river-cobble wall
        'kLLLLndLLnvdLLnv',  # 14 battered stone corner pier (x=0..5) + river cobbles
        'kLnnnvdcmmcdvnrc',  # 15
        'knnvvmddccddcmmd',  # 16
        'kmmcckdLrrnddccc',  # 17
        'kddddkdnnvvcdLLn',  # 18
        'kLLLLndmmccddnvv',  # 19 second massive corner pier block
        'kLnnnvdccdddcmmc',  # 20
        'knnvvmddLLnvdccd',  # 21
        'kmmcckdvnrrcdLrn',  # 22
        'kddddkdcmmcddnvv',  # 23
        'kLLLLnddccddcmmd',  # 24 third corner pier block
        'kLnnnvddLLnddccd',  # 25
        'knnvvmcdvvrcdLnn',  # 26
        'kmmcckddcmmdcnvv',  # 27
        'kddddkdLLrnvdLLr',  # 28
        'kLLLLncvnnmcdvnr',  # 29 basal corner footing block
        'kcccckddccmddccm',  # 30
        'kkkkkkkkkkkkkkkk',  # 31 grounded fortress base
    )

    m_rows = hoard_m_top13 + (
        'dddddddddddddddd',  # 13 deep overhang shadow under breastsummer beam
        'vdLLnvdLLrrvdLLn',  # 14 irregular river-cobble masonry (wraps x=15 'n' -> x=0 'v')
        'cdvnrcdvnnmcdvnr',  # 15
        'ddcmmdccmmcddcmm',  # 16
        'nddcccddddccddcc',  # 17
        'vcdLLnvdLLnvdLLr',  # 18 second boulder course
        'cddnvrcdvvvcdvnr',  # 19
        'ddcmmcdccmmddcmm',  # 20
        'vdccdddddccddccd',  # 21
        'rcdLrnvddLLnvdLn',  # 22 third boulder course
        'cddnvvcdvnnrcdvr',  # 23
        'ddcmmdccmmcddcmm',  # 24
        'nddccddddccddccd',  # 25
        'rcdLnndLLrnvdLLr',  # 26 fourth boulder course
        'mdcnvvcvnnmcdvnr',  # 27
        'cddccmdLLrnvdLLr',  # 28 basal heavy river boulders
        'ndcnvvcvnnmcdvnr',  # 29
        'cddccmddccmddccm',  # 30
        'kkkkkkkkkkkkkkkk',  # 31
    )

    # 1F fortified guardroom barred window set into the river-cobble wall beneath the continuous hoarding
    w_rows = hoard_m_top13 + (
        'dddddddddddddddd',  # 13 continuous overhang shadow under breastsummer
        'vdLLLLLLLLLLLLLn',  # 14 massive dressed stone window lintel set into cobbles
        'cdLnnnnnnnnnnLnr',  # 15 stone lintel face (x=2..13)
        'ddcLszzzzzzsLcmm',  # 16 heavy dressed stone jambs (x=3..4, 11..12) + deep window recess
        'nddLszIzzIzsLdcc',  # 17 twin gleaming vertical iron bars (x=6, 9)
        'vcdLszIzzIzsLLLr',  # 18
        'cddLsIIIIIIsLvnr',  # 19 horizontal wrought-iron guard crossbar
        'ddcLskIssIksLcmm',  # 20 crossbar shadow + vertical bars
        'vdcLszIzzIzsLccd',  # 21
        'rcdLszIzzIzsLdLn',  # 22
        'cddLszzzzzzsLdvr',  # 23 inner sill shadow
        'ddLLLLLLLLLLLLmm',  # 24 projecting dressed stone apron sill
        'ndnnnnnnnnnnnnnd',  # 25 stone sill front face
        'rcdkkkkkkkkkkLLr',  # 26 crisp cast shadow onto basal river cobbles
        'mdcnvvcvnnmcdvnr',  # 27
        'cddccmdLLrnvdLLr',  # 28
        'ndcnvvcvnnmcdvnr',  # 29
        'cddccmddccmddccm',  # 30
        'kkkkkkkkkkkkkkkk',  # 31
    )

    # Role d: continuous hoarding planking (y=0..10) & continuous breastsummer beam (y=10..12) ABOVE,
    # with the iron-strapped guardroom door starting cleanly beneath the beam at y=13..31!
    d_rows = hoard_m_top13 + (
        'ddLLLLLLLLLLLLdd',  # 13 dressed stone door lintel tucked cleanly beneath breastsummer beam
        'vdLnnnnnnnnnnLLn',  # 14 stone lintel face (x=2..13)
        'cdLsttttttttsLnr',  # 15 stone jamb piers + recessed dark-oak door head
        'ddcLwpopwpopwLmm',  # 16 10px wide iron-strapped dark-oak guardroom door (x=3..12)
        'nddLiHiiIiiHiLcc',  # 17 upper heavy wrought-iron hinge strap + corner rivets
        'vcdLkkkkkkkkkLLr',  # 18 strap shadow
        'cddLwpozzzpwoLnr',  # 19 barred iron judas-grille peephole frame
        'ddcLwpozIzpwoLmm',  # 20 iron bar inside judas grille (connected vertically -> 0 lone px)
        'vdcLwpozIzpwoLcd',  # 21
        'rcdLwpossspwoLLn',  # 22 peephole sill bevel
        'cddLwpopIHpwoLvr',  # 23 heavy iron garrison lockplate & latch ring (2px tall)
        'ddcLwpopIHpwoLmm',  # 24
        'nddLiHiiIiiHiLcd',  # 25 lower heavy wrought-iron hinge strap + rivets
        'rcdLkkkkkkkkkLLr',  # 26 strap shadow
        'mdcLwpopwpopwLvr',  # 27 lower solid dark-oak planks
        'cddLoooooooooLcm',  # 28 heavy oak kickplate
        'ndLLLLLLLLLLLLnr',  # 29 wide worn fortress stone threshold step tread
        'cdLnnnnnnnnnnscm',  # 30 stone threshold riser
        'kkkkkkkkkkkkkkkk',  # 31 grounded fortress base
    )

    r_rows = (
        'tttttttttttttttt',  # 00
        'oootoootoootooot',  # 01
        'wotpwotpwwotpwot',  # 02 right iron-bound corner timber post (x=11..15)
        'iIiiiIiiikiiIIit',  # 03
        'kkikkkikkkkkkkkt',  # 04
        'wotpwotpwwotpwot',  # 05
        'wotpwotpwwtoiHHt',  # 06 mid iron corner clasp on right post
        'wotpwotpwwotpwot',  # 07
        'iIiiiIiiikiiIIit',  # 08
        'wotpwotpwwotpwot',  # 09
        'yyyyyyyyyyyyyyyt',  # 10 continuous breastsummer top lip
        'pppppppppppppppt',  # 11 continuous breastsummer face
        'ooooooooooooooot',  # 12 breastsummer underside
        'dddddddddddkkkkd',  # 13 overhang shadow
        'vdLLnvdLLndLLLLk',  # 14 right battered stone corner pier (x=10..15)
        'cdvnrcdcmmcnnnLk',  # 15
        'ddcmmdccddmvvnnk',  # 16
        'nddcccddLrkccmmk',  # 17
        'vcdLLnvcnnkddddk',  # 18
        'cddnvrcdmmcLLLLk',  # 19
        'ddcmmcdccddnnnLk',  # 20
        'vdccddvdLLnvvnnk',  # 21
        'rcdLrncdvnkccmmk',  # 22
        'cddnvvcdcmkddddk',  # 23
        'ddcmmdddccdLLLLk',  # 24
        'nddccdddLLnnnnLk',  # 25
        'rcdLnncdvvrvvnnk',  # 26
        'mdcnvvddcmkccmmk',  # 27
        'cddccmdLLrkddddk',  # 28
        'ndcnvvcvnncLLLLk',  # 29
        'cddccmddcckcccck',  # 30
        'kkkkkkkkkkkkkkkk',  # 31
    )

    return _compose(l_rows, m_rows, w_rows, d_rows, r_rows, leg)


# =============================================================================
# 6. wall.timber.hoard — 요새 상층 목조 망루·코벨벽 2F/3F (Overhanging Timber Hoarding)
# =============================================================================
def cand_wall_timber_hoard(pal_fk=None):
    leg = _leg(
        pal_fk,
        'fantasy-kingdom',
        t=('shingle', 0),  # #312210 deep oak plank groove / corbel shadow
        o=('wood', 1),     # #452a17 shaded dark oak plank / corbel side
        w=('wood', 2),     # #5e3a1c mid dark oak plank / corbel body
        p=('wood', 3),     # #744c2a sunlit oak plank / corbel chamfer
        y=('wood', 5),     # #a26e36 sunlit oak lintel / shutter / sill highlight
        z=('iron', 0),     # #14121f deep arrow-embrasure interior shadow (interior only)
        k=('stone', 0),    # #37383c dark iron edge / overhang shadow on dressed stone
        s=('stone', 2),    # #5a5b62 dressed fortress stone joint / bevel shade
        b=('ashlar', 2),   # #595b58 mid-dark dressed fortress ashlar
        a=('ashlar', 3),   # #8d8c84 weathered mid fortress ashlar
        n=('stone', 3),    # #929491 neutral mid-light dressed fortress stone
        A=('ashlar', 5),   # #a8aaa7 light dressed fortress ashlar
        L=('stone', 4),    # #c4c6c3 sunlit dressed fortress stone highlight
        W=('stone', 5),    # #dee0dd crisp corner quoin / corbel pad glint
        i=('iron', 3),     # #646874 horizontal wrought-iron bolt strap
        I=('iron', 4),     # #848a92 iron bolt / embrasure bar highlight
        H=('iron', 5),     # #a8aeb0 bright steel bolt glint
    )

    # Full-height 2F/3F fortified dark-oak vertical hoarding planking (y=0..25) with wrought-iron
    # bolt straps & shuttered arrow-embrasure windows, supported at y=26..31 by diagonal dark-oak
    # corbel brackets resting on squared dressed grey fortress ashlar (ZERO river-cobble boulders!).
    l_rows = (
        'tttttttttttttttt',  # 00 dark eave shadow
        'toooootoootoooto',  # 01 under-eave timber shadow
        'tpwwotpwotpwwotp',  # 02 heavy corner oak post (x=0..4) + 4px vertical planks
        'tiHHiikiiIiiiIii',  # 03 upper horizontal wrought-iron bolt strap + corner clasp
        'tkkkkkkkikkkikkk',  # 04 strap bottom shadow
        'tpwwotpwotpwwotp',  # 05 vertical dark-oak hoarding planking
        'tpwwotpwotpwwotp',  # 06
        'tpwwotpwotpwwotp',  # 07
        'tpwwotpwotpwwotp',  # 08
        'tpwwotpwotpwwotp',  # 09
        'tpwwotpwotpwwotp',  # 10
        'tiHHiotpwotpwwop',  # 11 mid iron corner reinforcement clasp on left post
        'tkkkiotpwotpwwop',  # 12
        'tpwwotpwotpwwotp',  # 13
        'tpwwotpwotpwwotp',  # 14
        'tpwwotpwotpwwotp',  # 15
        'tpwwotpwotpwwotp',  # 16
        'tpwwotpwotpwwotp',  # 17
        'tpwwotpwotpwwotp',  # 18
        'tpwwotpwotpwwotp',  # 19
        'tiHHiikiiIiiiIii',  # 20 lower horizontal wrought-iron bolt strap + gleaming bolts
        'tkkkkkkkikkkikkk',  # 21 strap bottom shadow
        'tpwwotpwotpwwotp',  # 22 lower hoarding skirt planks
        'tpwwotpwotpwwotp',  # 23
        'tyyyyyyyyyyyyyyy',  # 24 projecting horizontal oak hoarding sill lip
        'tppppooooooooooo',  # 25 hoarding sill beam underside
        'sWWpwotkkkkpwotk',  # 26 diagonal dark-oak corbel brackets (x=3..6 & 11..14) under overhang
        'sWLpwoLLLLLpwoLL',  # 27 corbels step inward diagonally over sunlit dressed fortress stone
        'sWLpwAAAsAApwAAA',  # 28 corner quoin + mid corbel step on squared grey ashlar
        'sWLotnnnsnnotnnn',  # 29 corbel foot resting on dressed grey fortress stone
        'sWLLLsssssLLLLss',  # 30 squared dressed fortress stone course
        'ssssssssssssssss',  # 31 clean dressed stone bed joint onto lower castle wall
    )

    corbel_m_bot6 = (
        'kkpwotkkkkpwotkk',  # 26 wide top of twin dark-oak corbel brackets (x=2..5 & 10..13) + shadow
        'LLpwoLLLLLpwoLLL',  # 27 diagonal inward step of oak corbels + sunlit dressed stone cap
        'AApwAAAsAApwAAAs',  # 28 mid diagonal step of oak corbels + squared ashlar blocks
        'nnotnnnsnnotnnns',  # 29 oak corbel toes seated on dressed grey fortress stone
        'LLLLssssLLLLssss',  # 30 clean dressed grey ashlar masonry course
        'ssssssssssssssss',  # 31 clean mortar bed joint (zero river boulders!)
    )

    m_rows = (
        'tttttttttttttttt',  # 00
        'oootoootoootooot',  # 01
        'wotpwotpwwotpwop',  # 02 seamless 4px vertical dark-oak planks (x=15 'p' + x=0 'w')
        'iIiiiIiiiIiiiIii',  # 03 upper horizontal iron bolt strap
        'kkikkkikkkikkkik',  # 04
        'wotpwotpwwotpwop',  # 05
        'wotpwotpwwotpwop',  # 06
        'wotpwotpwwotpwop',  # 07
        'wotpwotpwwotpwop',  # 08
        'wotpwotpwwotpwop',  # 09
        'wotpwotpwwotpwop',  # 10
        'wotpIitpwwotpIip',  # 11 mid timber tie-bolts (2x2 iron washers -> 0 lone px)
        'wotpkitpwwotpkip',  # 12
        'wotpwotpwwotpwop',  # 13
        'wotpwotpwwotpwop',  # 14
        'wotpwotpwwotpwop',  # 15
        'wotpwotpwwotpwop',  # 16
        'wotpwotpwwotpwop',  # 17
        'wotpwotpwwotpwop',  # 18
        'wotpwotpwwotpwop',  # 19
        'iIiiiIiiiIiiiIii',  # 20 lower horizontal iron bolt strap
        'kkikkkikkkikkkik',  # 21
        'wotpwotpwwotpwop',  # 22
        'wotpwotpwwotpwop',  # 23
        'yyyyyyyyyyyyyyyy',  # 24 projecting oak hoarding sill lip
        'oooooooooooooooot'[:15] + 'o',  # 25 hoarding sill underside
    ) + corbel_m_bot6

    # Shuttered arrow-embrasure window in full-height timber hoarding
    w_rows = (
        'tttttttttttttttt',  # 00
        'oootoootoootooot',  # 01
        'wotpwotpwwotpwop',  # 02
        'iIiiiIiiiIiiiIii',  # 03 continuous upper iron bolt strap
        'kkikkkikkkikkkik',  # 04
        'wotyyyyyyyyyywop',  # 05 heavy oak arrow-embrasure lintel cap
        'wotoooooooooowop',  # 06 lintel underside
        'wotypzzzzzzpytop',  # 07 hinged dark-oak shutters (x=2..4 & 11..13) + embrasure opening
        'wotiIzIzzIziItop',  # 08 upper shutter iron hinge straps + twin vertical iron bars (x=6, 9)
        'wotkkzIzzIzkktop',  # 09 hinge strap shadows
        'wotpwzIzzIzpwtop',  # 10 shutter planks + vertical iron guard bars
        'wotpwzIzzIzpwtop',  # 11
        'wotpwIIIIIIpwtop',  # 12 gleaming cruciform iron embrasure crossbar
        'wotpwkIssIkpwtop',  # 13 crossbar shadow
        'wotpwzIzzIzpwtop',  # 14 lower embrasure shaft
        'wotpwzIzzIzpwtop',  # 15
        'wotiIzIzzIziItop',  # 16 lower symmetric shutter iron hinge straps
        'wotkkzIzzIzkktop',  # 17
        'wotypzzzzzzpytop',  # 18 embrasure bottom throat
        'wotyyyyyyyyyywop',  # 19 projecting heavy oak embrasure sill
        'iIikkkkkkkkkkkii',  # 20 sill shadow joins lower horizontal iron bolt strap
        'kkikkkikkkikkkik',  # 21
        'wotpwotpwwotpwop',  # 22
        'wotpwotpwwotpwop',  # 23
        'yyyyyyyyyyyyyyyy',  # 24 projecting oak hoarding sill lip
        'oooooooooooooooot'[:15] + 'o',  # 25
    ) + corbel_m_bot6

    # Upper-floor garrison gallery / hoist shutter door seated cleanly on the corbelled hoarding sill
    d_rows = (
        'tttttttttttttttt',  # 00
        'oootoootoootooot',  # 01
        'wotpwotpwwotpwop',  # 02
        'iIiiiIiiiIiiiIii',  # 03 continuous upper iron bolt strap
        'kkikkkikkkikkkik',  # 04
        'wotyyyyyyyyyywop',  # 05 oak gallery doorway lintel
        'wotpttttttttptop',  # 06 doorway head shadow
        'wotpopwpopwpwtop',  # 07 heavy vertical dark-oak gallery doors
        'wotiHiiIiiIiiHop',  # 08 top iron hinge band
        'wotkkkkkkkkkktop',  # 09
        'wotpopzzzzzpstop',  # 10 barred watch grille
        'wotpopzIzIzpstop',  # 11
        'wotpopzIzIzpstop',  # 12
        'wotpopssssspstop',  # 13
        'wotpopwpopwpwtop',  # 14
        'wotpopwpopIHwtop',  # 15 iron latch plate (2x2 -> 0 lone px)
        'wotpopwpopIHwtop',  # 16
        'wotpopwpopwpwtop',  # 17
        'wotpopwpopwpwtop',  # 18
        'wotpopwpopwpwtop',  # 19
        'iIiiHiiIiiIiiHii',  # 20 lower iron strap aligns with hoarding bolt strap
        'kkikkkkkkkkkkkik',  # 21
        'wotpopwpopwpwtop',  # 22
        'wotoooooooooowop',  # 23 door kickplate
        'yyyyyyyyyyyyyyyy',  # 24 continuous projecting hoarding sill lip
        'oooooooooooooooot'[:15] + 'o',  # 25
    ) + corbel_m_bot6

    r_rows = (
        'tttttttttttttttt',  # 00
        'oootoootoootooot',  # 01
        'wotpwotpwwotpwot',  # 02 right iron-bound corner oak post (x=11..15)
        'iIiiiIiiikiiHHit',  # 03
        'kkikkkikkkkkkkkt',  # 04
        'wotpwotpwwotpwot',  # 05
        'wotpwotpwwotpwot',  # 06
        'wotpwotpwwotpwot',  # 07
        'wotpwotpwwotpwot',  # 08
        'wotpwotpwwotpwot',  # 09
        'wotpwotpwwotpwot',  # 10
        'wotpwotpwwtoiHHt',  # 11 mid iron corner clasp on right post
        'wotpwotpwwtoikkt',  # 12
        'wotpwotpwwotpwot',  # 13
        'wotpwotpwwotpwot',  # 14
        'wotpwotpwwotpwot',  # 15
        'wotpwotpwwotpwot',  # 16
        'wotpwotpwwotpwot',  # 17
        'wotpwotpwwotpwot',  # 18
        'wotpwotpwwotpwot',  # 19
        'iIiiiIiiikiiHHit',  # 20
        'kkikkkikkkkkkkkt',  # 21
        'wotpwotpwwotpwot',  # 22
        'wotpwotpwwotpwot',  # 23
        'yyyyyyyyyyyyyyyt',  # 24 projecting oak hoarding sill lip
        'oooooooooooppppt',  # 25
        'kkpwotkkkkpwotWs',  # 26 diagonal dark-oak corbels + right dressed stone corner quoin
        'LLpwoLLLLLpwoLWs',  # 27
        'AApwAAAsAApwALWs',  # 28
        'nnotnnnsnnotnLWs',  # 29
        'ssLLLLsssssLLLWs',  # 30
        'ssssssssssssssss',  # 31
    )

    return _compose(l_rows, m_rows, w_rows, d_rows, r_rows, leg)


# =============================================================================
# Shared Mossy Ruin Palette Legend & Top 26 Rows (beodeul-noble)
# =============================================================================
def _mossy_leg(pal_bn=None):
    return _leg(
        pal_bn,
        'beodeul-noble',
        d=('cobble', 0),   # #2b3934 damp dark green-grey stone crevice
        k=('stone', 0),    # #37383c deep stone joint / cornice shadow
        e=('stone', 1),    # #3e403d weathered stone crack
        s=('stone', 2),    # #5a5b62 shaded temple stone
        c=('cobble', 2),   # #616266 sunken carved relief field
        v=('cobble', 3),   # #767084 aged violet-grey stone
        t=('cobble', 4),   # #928484 aged warm-taupe weathered stone
        n=('stone', 3),    # #929491 mid carved temple limestone
        m=('marble', 0),   # #9d9f9c weathered pale marble-limestone
        L=('stone', 4),    # #c4c6c3 sunlit megalithic stone face
        W=('stone', 5),    # #dee0dd bright carved cornice / flute highlight
        g=('ivy', 0),      # #264d2c deep emerald moss shadow / vine stem
        j=('ivy', 1),      # #4b8232 rich emerald moss body
        y=('ivy', 2),      # #6f9a43 lush mid-green moss cushion
        Y=('ivy', 3),      # #8bb14e sunlit emerald vine leaf
        M=('ivy', 4),      # #a8ca5c bright dew-lit moss tip
        z=('iron', 0),     # #14121f deep sanctum interior shadow (interior only)
        u=('wood', 1),     # #452a17 aged dark sanctum cedar door
        o=('wood', 2),     # #5e3a1c weathered sanctum door panel
        p=('wood', 3),     # #744c2a warm aged wood bevel
        i=('iron', 3),     # #646874 oxidized ancient bronze/iron band
        I=('iron', 4),     # #848a92 ancient temple metal relief
        H=('iron', 5),     # #a8aeb0 sanctum ring knocker glint
    )


_MOSSY_L_TOP26 = (
    'ddkkkkddggddkkkk',  # 00 damp ancient cornice soffit + moss pocket
    'eWWLLLkejyjeksss',  # 01 mossy corner column abacus + frieze shadow
    'eWLLLLMYyyjgWWLL',  # 02 fluted corner column capital + lush emerald moss crown
    'esnnnssyyjgkLnnn',  # 03 echinus moulding + hanging moss
    'ekkkkkkggddkssss',  # 04 column necking groove + frieze bed joint
    'eWLnLskeWWLLLLLL',  # 05 fluted temple column shaft (x=0..6) + megalithic block
    'eWLnLskeWLLmmttL',  # 06
    'eWLnLskeWLmmttnn',  # 07
    'eWLnLskeWLnnttvv',  # 08
    'eWLnLskeWnnvvsss',  # 09
    'eWLnLskennssssss',  # 10
    'eWLnLskejjygkkkk',  # 11 moss creeping in horizontal mortar joint
    'eWjyYgkeMYyjjWLL',  # 12 vine wraps across fluted column shaft
    'esyyjgkesyyjgLLm',  # 13
    'eWLjgskedggdeLmm',  # 14 weathered crack across column & stone
    'eWLnLskeWWLLmmtt',  # 15
    'eWLnLskeWLLmttnv',  # 16
    'eWLnLskeWLnntvvs',  # 17
    'eWLnLskekkkkggkk',  # 18 mortar bed joint
    'eWLnLskeWWWWyyLL',  # 19 lower megalithic block
    'eWLnLskeWLLmmjgn',  # 20
    'eWLnLskeWLmmttnn',  # 21
    'eWLnLskeWLnttvvs',  # 22
    'eWLyygkeWnvvssjg',  # 23 rising damp moss on column
    'esMYyjjessssjyYg',  # 24 lush moss cushion
    'ekyyjjgkkkkkyyjg',  # 25
)

_MOSSY_M_TOP26 = (
    'kkkkddggddkkkkdd',  # 00
    'ssssejyjgsssssks',  # 01
    'WWLLMYyyjgWWWWLL',  # 02 carved temple frieze + cascading emerald moss pad
    'LnnnyyjjgsLLmmnn',  # 03
    'ssssggjygkssssss',  # 04 frieze bed joint
    'LLLLLMMYygkWWLLL',  # 05 diagonal moss drapery spilling onto megalithic stone
    'LmmttyyjjgkWLLmm',  # 06
    'mttnngyyjgkWLmmt',  # 07
    'ttvvskkggkkkkkkn',  # 08 top edge of recessed carved sanctum niche
    'vssskdccWWWWccsn',  # 09 sunken carved stone relief tablet (x=4..13)
    'sssskdccWnnLccss',  # 10 geometric temple relief motif inside niche
    'kkkkkdcMYyLccskk',  # 11 moss tendril touches niche corner
    'WWLLkdcjyjLccWWL',  # 12
    'LLmmkdccWnnLccLm',  # 13
    'LmmtkdccWWWWccLm',  # 14
    'mmttknLLLLLLLLmt',  # 15 sunlit bottom inner bevel of recessed niche
    'ttnvskssssssssnv',  # 16
    'tvvseddeLmmttvvs',  # 17 weathered diagonal stone crack ('edde')
    'kkkkggkkkkkkggkk',  # 18 mossy horizontal mortar joint
    'WWWWYyjgWWWWyyLL',  # 19 lower megalithic stone course
    'LLmmyjjgkWLLmjgn',  # 20
    'mmttngggkWLmmtnn',  # 21
    'nttvvssskWLntvvs',  # 22
    'vvsssscskWnvMYyg',  # 23 lower-right lush moss shrub
    'ssssssskkssjYYjg',  # 24
    'kkkkkkggkkkjyjjg',  # 25
)

_MOSSY_W_TOP26 = (
    'kkkkddggddkkkkdd',  # 00
    'ssssejyjgsssssks',  # 01
    'WWLLMYyyjgWWWWLL',  # 02
    'LnnnyyjjgsLLmmnn',  # 03
    'ssssggWWWWssssss',  # 04 carved arched sanctum window keystone top
    'LLLWWWLnnLWWWLLL',  # 05 monumental semicircular stone archivolt
    'LmWLnkzzzzknLWmm',  # 06 deep shadowed sanctum alcove crown
    'mtWnsMYLnYysnLmt',  # 07 central stone mullion (x=7..8 'Ln') + hanging ivy tendrils
    'tvWnzjyLnjjzznvv',  # 08 hanging ivy tendrils in both twin lancets
    'vsWnzzgLnzzzznss',  # 09
    'ssWnzzzLnzzzznss',  # 10
    'kkWnzzzLnzzzznkk',  # 11
    'WWLnsLLLLLLnsnWL',  # 12 weathered stone tracery transom bar
    'LLWnkzzLnzzkznLm',  # 13
    'LmWnzzzLnzzzznLm',  # 14 deep sanctum shadow (#14121f interior)
    'mmWnzzzLnzzzznmt',  # 15
    'ttWnzzzLnzzzjYvv',  # 16 ivy creeping onto right window jamb
    'tvWnzzjLnzjyjYYs',  # 17
    'kkWnsjyLnjyjjjkk',  # 18 moss nestled in lower window corners
    'WWWWWWWWWWWWyyLL',  # 19 projecting weathered stone sill + moss cushion
    'LLLLLLmmLLLLjjgn',  # 20 stone sill front face
    'mmkkkkkkkkkkggnn',  # 21 deep shadow under sill
    'nttvvssskWLntvvs',  # 22 megalithic blocks below window
    'vvsssscskWnvMYyg',  # 23
    'ssssssskkssjYYjg',  # 24
    'kkkkkkggkkkjyjjg',  # 25
)

_MOSSY_D_TOP26 = (
    'kkkkddggddkkkkdd',  # 00
    'ssssejyjgsssssks',  # 01
    'WWLLMYWWWWWWWWLL',  # 02 monumental carved temple portal pediment + moss
    'LnnYYyWLLWWLLmnn',  # 03 prominent weathered keystone ('WLLW') + moss garland
    'ssjyjgWLnnnnLWss',  # 04 stepped stone architrave
    'LLjjgWLnzzzznWWL',  # 05 deep shadowed sanctum tympanum ('zzzz')
    'LmggWLnzzzzzznLm',  # 06
    'mtWWLnziiiiiznmt',  # 07 ancient carved stone/bronze lintel bar inside portal
    'tvWLnkzzzzzzknvv',  # 08
    'vsWLnzuoopuoznss',  # 09 aged dark cedar double temple doors (#452a17/#5e3a1c/#744c2a)
    'ssWLnzuopuuoznss',  # 10
    'kkWLnziIiiIiznkk',  # 11 upper oxidized bronze/iron temple relief band
    'WWWLnzuopuuoznWL',  # 12 massive carved portal jamb blocks
    'LLWLnzuopuuoznLm',  # 13
    'LmWLnzuopuuoznLm',  # 14
    'mmWLnzuoopuoznmt',  # 15
    'ttWLnzuoHpuHznvv',  # 16 twin sanctum ring knockers ('H' #a8aeb0)
    'tvWLnzuoIpuIzvvs',  # 17 ring knocker lower loops
    'kkWLnzuopuuoznkk',  # 18
    'WWWLnziIiiIiznLL',  # 19 lower oxidized temple door band
    'LLWLnzuopuuozngn',  # 20
    'mmWLnzuopuuoznnn',  # 21
    'ntWLnzuopuuozvvs',  # 22
    'vvWLnzuopuuoMYyg',  # 23 moss creeping beside right portal jamb
    'ssWLnzuuuuuojYYg',  # 24
    'kkWLnkkkkkkkkjjg',  # 25 deep threshold shadow
)

_MOSSY_R_TOP26 = (
    'kkkkddggddkkkkdd',  # 00
    'sssksejyjekWLLss',  # 01 right fluted temple corner column capital (x=9..15)
    'WWLLgjyyYMWLLLss',  # 02 mossy capital crown
    'LnnnkgsyyssnnLse',  # 03
    'sssskddggkkkkkke',  # 04
    'LLLLLLWWekWLnLse',  # 05 right fluted column shaft (x=9: groove 'k', x=10..14: flutes, x=15: 'e')
    'LmmttLLWekWLnLse',  # 06
    'mmttnnLWekWLnLse',  # 07
    'ttvvnnLWekWLnLse',  # 08
    'vvsssnnWekWLnLse',  # 09
    'ssssssnnekWLnLse',  # 10
    'kkkkgjyjekWLnLse',  # 11
    'WWLLjjyYMekYyjse',  # 12 cascading moss across right fluted column
    'LLmmgjyysekjyyse',  # 13
    'Lmmtedggdekjggse',  # 14 weathered crack + moss stem
    'mmttLLWWekWLnLse',  # 15
    'ttnvtmLLekWLnLse',  # 16
    'tvvstnnLekWLnLse',  # 17
    'kkggkkkkekWLnLse',  # 18 aligned straight fluted column shaft
    'WWWWyyLLekWLnLse',  # 19
    'LLmmjgnLekWLnLse',  # 20
    'mmttnnLLekWLnLse',  # 21
    'nttvvsnLekWLnLse',  # 22
    'vvssjgvWekgyyLse',  # 23 moss cushion on right column
    'ssssgYyjsejjYMse',  # 24
    'kkkkgjyykkkkjjke',  # 25
)


# =============================================================================
# 7. wall.ruin.mossy — 고대 이끼 석조 유적·신전벽 1F (Ancient Mossy Temple Stone)
# =============================================================================
def cand_wall_ruin_mossy(pal_bn=None):
    leg = _mossy_leg(pal_bn)

    l_rows = _MOSSY_L_TOP26 + (
        'eWWWWWLLWWWWyyLL',  # 26 moulded attic column base + temple plinth torus
        'eWLLLLnLLLLnjjgn',  # 27
        'eLLnnssLLmmttvvs',  # 28
        'essssjgssvvssjyg',  # 29 damp moss along grounded temple stones
        'edddjjgddddggjjg',  # 30
        'dddddddddddddddd',  # 31 grounded damp dark temple stone (#2b3934)
    )
    m_rows = _MOSSY_M_TOP26 + (
        'WWWWLLyyWWWWjjLL',  # 26 mossy temple plinth torus
        'LLLLnnjgLLLLggnn',  # 27
        'LmmttvvssLmmtvvs',  # 28
        'svvssjygssvvsjyg',  # 29
        'dddggjjgdddggjjg',  # 30
        'dddddddddddddddd',  # 31
    )
    w_rows = _MOSSY_W_TOP26 + (
        'WWWWLLyyWWWWjjLL',  # 26
        'LLLLnnjgLLLLggnn',  # 27
        'LmmttvvssLmmtvvs',  # 28
        'svvssjygssvvsjyg',  # 29
        'dddggjjgdddggjjg',  # 30
        'dddddddddddddddd',  # 31
    )
    d_rows = _MOSSY_D_TOP26 + (
        'WWWWWWWWWWWWyyLL',  # 26 upper monumental stone temple step tread
        'LLWWWWWWWWWWLLnn',  # 27 lower wider temple step tread
        'LmYYjLLLLLLjYYvs',  # 28 moss-edged temple steps ('YYj' / 'jYY')
        'svjjgssssssgjjyg',  # 29 step riser + damp moss
        'dddggddddddggjjg',  # 30
        'dddddddddddddddd',  # 31
    )
    r_rows = _MOSSY_R_TOP26 + (
        'WWWWLLyyWWWWLLse',  # 26 moulded column base + plinth torus
        'LLLLnngjLLLLnnse',  # 27
        'LmmttvvsmmLLnnse',  # 28
        'svvssjygssssjgse',  # 29
        'dddggjjgddddjgde',  # 30
        'dddddddddddddddd',  # 31
    )
    return _compose(l_rows, m_rows, w_rows, d_rows, r_rows, leg)


# =============================================================================
# 8. wall.ruin.mossy.upper — 고대 이끼 석조 유적 상층벽 2F (Flush Weathered Courses)
# =============================================================================
def cand_wall_ruin_mossy_upper(pal_bn=None):
    leg = _mossy_leg(pal_bn)

    # Flush weathered megalithic stone courses & continuous fluted corner columns at y=26..31
    # (ZERO ground plinth torus and ZERO #2b3934 ground crease) for seamless 2F stacking!
    l_bot6 = (
        'eWLnLskeWWLLyyLW',  # 26 fluted column shaft continues + flush megalithic block top
        'eWLnLskeWLLmmjgL',  # 27
        'eWLnLskeWLmmttnm',  # 28
        'eWLnLskeWLnnttvn',  # 29
        'eWLnLskeWnnvvssv',  # 30
        'eWLnLskennvvsjgs',  # 31 flush weathered stone & column shaft bottom (no ground crease)
    )
    m_bot6 = (
        'WWLLyyjgWWWWLLWW',  # 26 flush weathered megalithic stone course (wraps W->W)
        'LLmmjjgnWLLmmtLL',  # 27 (wraps L->L)
        'mmttnngkWLmmttmm',  # 28 (wraps m->m)
        'nttvvsskWLnttvvn',  # 29 (wraps n->n)
        'vvssssskWnvsssvv',  # 30 (wraps v->v)
        'ssvvjygkssvvssvs',  # 31 flush weathered stone bottom edge (wraps s->s)
    )
    d_bot6 = (
        'WWLLLLLLLLLLyyWW',  # 26 flush carved stone sill beneath upper sanctum doorway
        'LLmmnnnnnnmmjjLL',  # 27
        'mmttnngkWLmmttmm',  # 28 flush megalithic stone course
        'nttvvsskWLnttvvn',  # 29
        'vvssssskWnvsssvv',  # 30
        'ssvvjygkssvvssvs',  # 31
    )
    r_bot6 = (
        'WWLLyyLLekWLnLse',  # 26 flush megalithic stone + continuous right fluted column shaft
        'LLmmjgnLekWLnLse',  # 27
        'mmttnnLLekWLnLse',  # 28
        'nttvvsnLekWLnLse',  # 29
        'vvsssnnWekWLnLse',  # 30
        'svvssjgvekWLnLse',  # 31 flush weathered stone & right column shaft bottom
    )

    return _compose(
        _MOSSY_L_TOP26 + l_bot6,
        _MOSSY_M_TOP26 + m_bot6,
        _MOSSY_W_TOP26 + m_bot6,
        _MOSSY_D_TOP26 + d_bot6,
        _MOSSY_R_TOP26 + r_bot6,
        leg,
    )


# =============================================================================
# Exported Item Schemas & Builder Registry (All 8 Items)
# =============================================================================
DIVERSE_ITEMS = {
    'wall.brick.red': {
        'theme': 'fantasy-kingdom',
        'schema': _wall_schema(
            'wall.brick.red',
            '붉은 벽돌 상가·길드벽 1층 (Red-Brick Merchant & Guild 1F)',
            '따뜻한 적벽돌 러닝본드 조적 + 밝은 석회암 장단 모서리 귀틀돌(quoin) + 석재 인방·돌출 창대 상가 창 + 매끄러운 석재 문설주와 10px 오크 양개 길드문 + 석회암 기단.',
            ['roof', 'stone', 'cobble', 'ashlar', 'wood', 'slate', 'iron', 'plaster'],
        ),
    },
    'wall.brick.red.upper': {
        'theme': 'fantasy-kingdom',
        'schema': _wall_schema(
            'wall.brick.red.upper',
            '붉은 벽돌 상가·길드 상층벽 2층 (Red-Brick Upper Storey)',
            '상층 전용 적벽돌 러닝본드 조적 + 석회암 장단 모서리 귀틀돌 + 4분할 새시 창. 하단 y=26..31 까지 적벽돌 조적이 끊김 없이 이어져(석재 기단·접지선 없음) band.trim 위 이중 석재 띠를 제거한다.',
            ['roof', 'stone', 'ashlar', 'wood', 'slate', 'iron', 'plaster'],
        ),
    },
    'wall.brick.clock': {
        'theme': 'fantasy-kingdom',
        'schema': _wall_schema(
            'wall.brick.clock',
            '붉은 벽돌 시계탑 상단벽 3층 (2-Col Clocktower Gilded Dial)',
            '2열(L+R) 시계탑 상단 전용 적벽돌 벽. l(x=10..15,y=7..18)+r(x=0..5,y=7..18) 이음선 중앙에 12×12 원형 금장 베젤(#c97a33/#f0df97)·아이보리 다이얼(#f7fdff)·10시10분 시침/분침(#14121f) 타운홀 대형 시계를 배치하고 하단 y=26..31 은 적벽돌로 마감한다.',
            ['roof', 'stone', 'ashlar', 'wood', 'slate', 'iron', 'plaster'],
        ),
    },
    'wall.tudor.dark': {
        'theme': 'fantasy-kingdom',
        'schema': _wall_schema(
            'wall.tudor.dark',
            '백회 흑목 튜더 장원벽 (High-Contrast Tudor Whitewash & Dark-Oak Jetty)',
            '고대비 순백 회벽 + 굵은 다크초콜릿 오크 골조·셰브런·X자 가새 + 다이아몬드 납창·화분 창대·등불 반사광 + 철제 경첩 아치 튜더문 + 하단 y=26..31 다크오크 토대보·조각 제티 몰딩(강돌 기단 완전 제거).',
            ['plaster', 'timber', 'shingle', 'wood', 'stone', 'iron', 'roof', 'slate', 'grass'],
        ),
    },
    'wall.timber.fort': {
        'theme': 'fantasy-kingdom',
        'schema': _wall_schema(
            'wall.timber.fort',
            '요새 목석 수비대 1층벽 (1F Fortified Hoarding Over River-Cobble)',
            '1층 수비대 전용 목석 요새벽. 전 칸(d 포함) 상부 y=0..10 수직 다크오크 판벽·수평 철띠와 y=10..12 수평 목재 브레스트서머 보가 끊김 없이 이어지고, 하부 y=13..31 에 불규칙 강돌 석축·쇠창살 창·철띠 수비대 문을 배치한다.',
            ['wood', 'shingle', 'timber', 'stone', 'cobble', 'iron'],
        ),
    },
    'wall.timber.hoard': {
        'theme': 'fantasy-kingdom',
        'schema': _wall_schema(
            'wall.timber.hoard',
            '요새 상층 목조 망루·코벨벽 2·3층 (2F/3F Overhanging Timber Hoarding)',
            '2·3층 병영·감시탑 상부 전용 돌출 목조 망루벽. y=0..25 전고 수직 다크오크 판벽·수평 철제 볼트띠·덧창 십자 총안창을 갖추고, y=26..31 은 다듬은 회색 성채 마름돌 위에 다크오크 사선 코벨 브래킷이 받친다(공중 강돌 완전 제거).',
            ['wood', 'shingle', 'timber', 'stone', 'ashlar', 'iron'],
        ),
    },
    'wall.ruin.mossy': {
        'theme': 'beodeul-noble',
        'schema': _wall_schema(
            'wall.ruin.mossy',
            '고대 이끼 석조 유적·신전벽 1층 (Ancient Mossy Temple Stone 1F)',
            '풍화된 거석 신전 조적 + 에메랄드 이끼·처진 덩굴 + 골 패인 신전 모서리 석주 + 깊은 그늘 아치 성소 창 + 조각 쐐기돌 고대 신전 정문 + 이끼 낀 석조 기단.',
            ['stone', 'cobble', 'marble', 'ivy', 'wood', 'iron'],
        ),
    },
    'wall.ruin.mossy.upper': {
        'theme': 'beodeul-noble',
        'schema': _wall_schema(
            'wall.ruin.mossy.upper',
            '고대 이끼 석조 유적 상층벽 2층 (Ancient Mossy Upper Storey)',
            '상층 전용 풍화 거석 신전 조적 + 에메랄드 이끼·처진 덩굴 + 연속 골 패인 모서리 석주. 하단 y=26..31 돌출 기단·접지선을 제거하고 평탄한 풍화 석재 코스로 마감해 1층 wall.ruin.mossy 위에 이음매 없이 적층된다.',
            ['stone', 'cobble', 'marble', 'ivy', 'wood', 'iron'],
        ),
    },
}

DIVERSE_BUILDERS = {
    'wall.brick.red': cand_wall_brick_red,
    'wall.brick.red.upper': cand_wall_brick_red_upper,
    'wall.brick.clock': cand_wall_brick_clock,
    'wall.tudor.dark': cand_wall_tudor_dark,
    'wall.timber.fort': cand_wall_timber_fort,
    'wall.timber.hoard': cand_wall_timber_hoard,
    'wall.ruin.mossy': cand_wall_ruin_mossy,
    'wall.ruin.mossy.upper': cand_wall_ruin_mossy_upper,
}

CANDIDATES = {item_id: {'A': fn} for item_id, fn in DIVERSE_BUILDERS.items()}
