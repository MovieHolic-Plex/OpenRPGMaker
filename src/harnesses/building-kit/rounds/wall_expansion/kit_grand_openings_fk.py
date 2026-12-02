"""Monumental multi-tile (3x3, 3x2, 2x2) doors & windows for building-kit (fantasy-kingdom).

Standalone module authoring 7 monumental architectural openings (`extra.*` placed via
`assemble.py` `extras` with `on: "wall"`) strictly locked to
`harness-data/building-kit/fantasy-kingdom/palette.json` (53 colors, ZERO `#000000`,
100% binary alpha):
  1. extra.gate.colossal_3x3      -> cand_extra_gate_colossal_3x3(pal)      (48x48, 3x3 tiles)
  2. extra.gate.obsidian_3x2      -> cand_extra_gate_obsidian_3x2(pal)      (48x32, 3x2 tiles)
  3. extra.gate.cathedral_3x2     -> cand_extra_gate_cathedral_3x2(pal)     (48x32, 3x2 tiles)
  4. extra.gate.guild_arch_2x2    -> cand_extra_gate_guild_arch_2x2(pal)    (32x32, 2x2 tiles)
  5. extra.win.cathedral_rose_3x2 -> cand_extra_win_cathedral_rose_3x2(pal) (48x32, 3x2 tiles)
  6. extra.win.arcane_orrery_3x2  -> cand_extra_win_arcane_orrery_3x2(pal)  (48x32, 3x2 tiles)
  7. extra.win.guild_bay_2x2      -> cand_extra_win_guild_bay_2x2(pal)      (32x32, 2x2 tiles)
"""
from __future__ import annotations

import os
import sys

_BK_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', 'src', 'harnesses', 'building-kit')
)
if _BK_DIR not in sys.path:
    sys.path.insert(0, _BK_DIR)

import dot  # noqa: E402

THEME = 'fantasy-kingdom'
ROUND = 'sixty-four-buildings-openings-fk'
WAVE = 'grand-openings-fk'


def _resolve_color(pal, ramp: str, tone: int) -> tuple[int, int, int]:
    """Resolve (ramp, tone) from passed palette dict (or default fantasy-kingdom palette) with zero hex literals."""
    if pal is None:
        return dot.C(THEME, ramp, tone)
    ramps = pal['ramps'] if isinstance(pal, dict) and 'ramps' in pal else pal
    seq = ramps[ramp]
    idx = len(seq) + tone if tone < 0 else min(tone, len(seq) - 1)
    val = seq[idx]
    if isinstance(val, str):
        return dot.hx(val)
    return tuple(int(v) for v in val[:3])


def _legend(pal, **mapping) -> dict[str, tuple[int, int, int]]:
    return {k: _resolve_color(pal, r, t) for k, (r, t) in mapping.items()}


def _opening_schema(
    item_id: str,
    title: str,
    size: tuple[int, int],
    is_gate: bool,
    brief: str,
    accept: list[str],
    extra_ramps: list[str],
) -> dict:
    w_tiles, h_tiles = size
    piece = {
        'id': 'x',
        'role': 'x',
        'title': title,
        'at': [0, 0],
        'size': [w_tiles, h_tiles],
        'kind': 'extra',
        'qMin': 0.55,
    }
    if is_gate:
        piece['foot'] = True
    return {
        'id': item_id,
        'wave': 'extra',
        'kind': 'set',
        'title': title,
        'size': [w_tiles, h_tiles],
        'layer': 'lower',
        'walk': 'X 막힘 · 중앙 통로 o' if is_gate else 'X 막힘(벽면 부착 창)',
        'brief': brief,
        'accept': accept,
        'extraRamps': list(extra_ramps),
        'pieces': [piece],
        'joins': [],
    }


# ============================================================================
# 1. extra.gate.colossal_3x3 — 초거대 3×3 성채 대성문 (48x48px, 3x3 tiles)
# ============================================================================
def cand_extra_gate_colossal_3x3(pal=None):
    """48x48 Colossal Castle Drawbridge & Portcullis Mega-Gate (spans 1F + lower 2F).

    Features:
      - Stepped dressed fortress ashlar arch surround with transparent upper spandrels
      - Carved royal sapphire-and-gold heater-shield keystone at arch crown
      - Heavy forged-iron portcullis grid & downward iron spikes + drawbridge chains
      - Massive double-leaf iron-studded dark-oak drawbridge gates with twin ring knockers
      - Twin blazing warm-gold wall braziers flanking the thick battered stone gate piers
      - 100% flush grounded bottom edge (y=47) matching wall.castle.mega_gate plinth
    """
    leg = _legend(
        pal,
        # Dressed fortress stone & ashlar surround
        H=('stone', 5),    # crisp sunlit keystone & left-arch bevel highlight
        G=('stone', 4),    # sunlit dressed limestone face
        F=('ashlar', 5),   # mid-light pillowed ashlar block
        E=('stone', 3),    # neutral dressed ashlar midtone
        D=('ashlar', 3),   # weathered warm-grey ashlar
        C=('stone', 2),    # cool recessed arch molding & right-side bevel
        A=('ashlar', 1),   # deep stone joint & right outer pier shadow
        T=('stone', 1),    # dark battered talus stone
        S=('stone', 0),    # deep under-arch & under-lintel shadow
        Z=('ashlar', 0),   # grounded plinth base (y=47) & deep masonry crease
        Q=('cobble', 1),   # weathered lower talus block
        # Royal shield keystone & twin blazing wall braziers
        O=('roof', 4),     # bright gold flame core & royal shield cross/crown
        Y=('roof', 3),     # rich amber flame & burnished bronze shield trim
        P=('roof', 2),     # warm bronze sconce glow & stone bounce light
        R=('roof', 1),     # crimson-ember flame tongue & royal heraldic quarter
        B=('slate', 2),    # royal sapphire heraldic shield quarter
        N=('slate', 1),    # shaded sapphire shield recess
        # Forged-iron portcullis, spikes, chains & gate straps
        V=('iron', 0),     # deep gatehouse cavern void behind portcullis
        J=('iron', 1),     # dark forged iron cresset basket & inner jamb shadow
        K=('iron', 2),     # dark iron strap & portcullis shadow bar
        L=('iron', 3),     # mid steel portcullis bar & hinge strap
        M=('iron', 4),     # sunlit forged-iron portcullis bar & chain link
        I=('iron', 5),     # specular steel spike tip & rivet stud
        # Double-leaf dark-oak drawbridge gates
        U=('timber', 0),   # deep center-leaf meeting seam
        W=('wood', 1),     # dark oak recessed plank shadow
        X=('wood', 2),     # mid-dark oak plank
        a=('wood', 3),     # warm seasoned oak plank body
        b=('wood', 4),     # sunlit left-leaf oak plank highlight
        c=('wood', 6),     # warm brass-lit oak catchlight
    )

    rows = [
        # 00..11: Crown of stepped ashlar arch + carved royal shield keystone
        '..................HHHHHHHHHH....................',  # 00
        '..............HHHHGGGGFFGGGGCCCC................',  # 01
        '...........HHHGGGGFFHEOOEHFFGGGGCCC.............',  # 02
        '.........HHGGGFFEEEEHYOOYHCCFFFFGGGCC...........',  # 03
        '.......HHGGFFEECCCCCHBBOORRCCHEEEFFGGCC.........',  # 04
        '......HGGFFECGGGGFFFHBBOORRHFFFGGGGCEFGCC.......',  # 05
        '.....HGFFECGGHHHHGGGHYYYYYYHGGGGGFFCCCEFGCC.....',  # 06
        '....HGFECCGHHGGGGFFFHNNYRRRHFFFGGGGFFCCCEGGC....',  # 07
        '...HGFECGHHGGFFFFEEECHNYRRHCFFFFEEEFFGGCCCEGC...',  # 08
        '..HGFECGHGGFFEECCCCSSCCYYCCSSCCCCEEEEFGGCCCEGC..',  # 09
        '..HGEECGGFFECSSSSSSSSVVMMVVSSSSSSSSCCEEFGGCEGC..',  # 10
        '.HGGECGGFECSSVVIMVVVVVVMLVVVVVVMIvvSSCCEFGGCEGC.'.replace('v', 'V'),  # 11
        # 12..24: Raised forged-iron portcullis grid, drawbridge chains & sharp iron spikes
        '.HGEECGFECSVVIMLVVMLVVVMLVVVMLVVLMIVVSSCEFGGCEGC',  # 12
        '.HGECGFECSVVMLVVVVMLVVVMLVVVMLVVVVLMVVSSCEFGCEGC',  # 13
        'HGGECGFECSVMMMMMMMMMMMMMMMMMMMMMMMMMMVSSCEFGGCEG',  # 14
        'HGFFCGFECSVLLLLLLLLLLLLLLLLLLLLLLLLLLVSSCEFFGCEG',  # 15
        'HGFFCGFECSVVMLVVIMLVVVVMLVVVVMLIVVLMVVSSCEFFGCEG',  # 16
        'HEECCGFFCSVVMLVVLKVVVVVMLVVVVVKLVVLMVVSSCEFFCCEG',  # 17
        'HGGFFGFFCSVMMMMMMMMMMMMMMMMMMMMMMMMMMVSSCEFFGGCA',  # 18
        'HGGGFFFFCSVLLLLLLLLLLLLLLLLLLLLLLLLLLVSSCEFFFGGCA'[:48],  # 19 placeholder fix below
    ]
    # Build complete exact 48x48 grid cleanly row-by-row (symmetric crown + stepped mortar joints on dx=0!)
    rows = [
        # y=00..10: Monumental stepped ashlar arch & carved royal shield keystone
        '...................HHHHHHHHHH...................',  # 00
        '...............HHHHGGGGFFGGGGCCCC...............',  # 01
        '............HHHGGGGFFHEOOEHFFGGGGCCC............',  # 02
        '..........HHGGGFFEEEEHYOOYHCCFFFFGGGCC..........',  # 03
        '........HHGGFFEECCCCCHBBOORRCCHEEEFFGGCC........',  # 04
        '......HHGGFFECGGGGFFFHBBOORRHFFFGGGGCEFGCC......',  # 05
        '.....HGGFFECGGHHHHGGGHYYYYYYHGGGGGFFCCCEFGCC....',  # 06
        '....HGFFECCGHHGGGGFFFHNNYRRRHFFFGGGGFFCCCEGGC...',  # 07
        '...HGFECGHHGGFFFFEEECHNYRRHCFFFFEEEFFGGCCCEGC...',  # 08
        '..HGFECGHGGFFEECCCCSSCCYYCCSSCCCCEEEEFGGCCCEGC..',  # 09
        '..HGEECGGFFECSSSSSSSSVVMMVVSSSSSSSSCCEEFGGCEGC..',  # 10
        # y=11..23: Forged-iron portcullis grid, chain hoists & gleaming spikes
        '.HGGECGGFECSSVVIMVVVVVVMLVVVVVVMIVVSSCCEFGGCEGC.',  # 11
        '.HGEECGFECSVVIMLVVMLVVVMLVVVMLVVLMIVVSSCEFGGCEGC',  # 12
        '.HGECGFECSVVMLVVVVMLVVVMLVVVMLVVVVLMVVSSCEFGCEGA',  # 13
        'HGGECGFECSVIMMMMMMMMMMMMMMMMMMMMMMMMIVSSCEFGGCEA',  # 14
        'CGFFCGFECSVLLLLLLLLLLLLLLLLLLLLLLLLLLVSSCEFFGCEA',  # 15 stepped mortar joint at dx=0
        'HGFFCGFECSVVMLVVIMLVVVVMLVVVVMLIVVLMVVSSCEFFGCEA',  # 16
        'HEECCGFFCSVVMLVVLKVVVVVMLVVVVVKLVVLMVVSSCEFFCCEA',  # 17
        'HGGFFGFFCSVIMMMMMMMMMMMMMMMMMMMMMMMMIVSSCEFFGGCA',  # 18
        'HGGGFFFFCSVLLLLLLLLLLLLLLLLLLLLLLLLLLVSSCEFFFGCA',  # 19
        'HGFFEEEECCVVMLVVVVMLVVVMLVVVMLVVVVLMVVSSCEEEFFCA',  # 20
        'CCCCCCCCCSVVMLVVVVMLVVVMLVVVMLVVVVLMVVSSCCCCCCCA',  # 21 stepped mortar joint at dx=0
        'HGGPRRGGCSVIMMMMMMMMMMMMMMMMMMMMMMMMIVSSCGGRRPCA',  # 22 3-tongue crimson flame tips
        'HGPYOOYGCSVVMLVVVVMLVVVMLVVVMLVVVVLMVVSSCGYOOYCA',  # 23 blazing gold braziers
        # y=24..26: Portcullis iron teeth over top of massive double-leaf oak drawbridge gates
        'HGPOOOYGCSWWIIWWWWIIWWWIIWWWIIWWWWIIWWSSCGYOOOCA',  # 24
        'HGPYOOYPCSWWIIWWWWIIWWWUUWWWIIWWWWIIWWSSCPYOOYCA',  # 25
        'CGFFMMFFCSWbaXbaXbaXbaWUUXaXbaXbaXaaXWSSCFFMMFCA',  # 26 stepped mortar joint + iron brazier rim
        # y=27..39: Thick ashlar piers + brazier brackets + iron-strapped studded oak gates
        'HGGGJJGGCSMKMMMMMMMMMMWUUMMMMMMMMMMMKMSSCGGJJGCA',  # 27 wrought-iron brazier bowl + strap
        'HGFFLLFFCSLIKLLLLILLLLWUULLLLILLLLKILISSCFFLLFCA',  # 28
        'HEEECEEECSWbaXbaXbaXbaWUUXaXbaXbaXaaXWSSEECEEEAA',  # 29
        'CCCCCCCCCSWbaXbaXbaXbaWUUXaXbaXbaXaaXWSSCCCCCCAA',  # 30 stepped mortar joint at dx=0
        'HGGGFFFFCSWbaXbaXbaXbaWUUXaXbaXbaXaaXWSSCFFFGGAA',  # 31
        'HGGFFFEECSWbaXbaXOOXbaWUUXaXOOXbaXaaXWSSCEEFFGAA',  # 32 twin golden/brass ring knockers
        'HGFFEEEECSWbaXbaOYYObaWUUXaOYYObaXaaXWSSCEEEFFAA',  # 33
        'HEEEDDDDCSSMKMMMKYYKMMWUUMMKYYKMMMKMKSSCDDDDEEAA',  # 34 middle heavy iron strap band
        'CCCCCCCCCSSLIKLLLLILLLWUULLLILLLLKILISSCCCCCCCAA',  # 35 stepped mortar joint at dx=0
        'HGGGFFFFCSWbaXbaXbaXbaWUUXaXbaXbaXaaXWSSCFFFGGAA',  # 36
        'HGGFFFEECSWbaXbaXbaXbaWUUXaXbaXbaXaaXWSSCEEFFGAA',  # 37
        'HGFFEEEECSWbaXbaXbaXbaWUUXaXbaXbaXaaXWSSCEEEFFAA',  # 38
        'CCCCCCCCCSSMKMMMMMMMMMWUUMMMMMMMMMMKMSSCCCCCCCAA',  # 39 lower iron drawbridge shoe band
        # y=40..47: Battered cyclopean talus piers & heavy iron-bound threshold flush to ground
        'HHGGGGFFCSSLIKLLLLILLLWUULLLILLLLKILISSCFFGGGGCA',  # 40 matches mega_gate y=24 water-table
        'HGGFFFFECSWbaXbaXbaXbaWUUXaXbaXbaXaaXWSSCEFFFFGA',  # 41
        'CFFEEEDDCSWbaXbaXbaXbaWUUXaXbaXbaXaaXWSSCDDEEFFA',  # 42 stepped mortar joint at dx=0
        'HQQQCCQQCSWWWWWWWWWWWWUUUUWWWWWWWWWWWWSSCQQCCQQA',  # 43 recessed bottom gate shadow
        'HDDDCCDDCSGGGGGGGGFFFFEEEEFFFFGGGGGGGGSSCDDCCDDA',  # 44 heavy roadway stone lintel step
        'CQQQAAQQCSEEEEEEEEEEEEDDDDEEEEEEEEEEEESSCQQAAQQA',  # 45 worn carriage stone step
        'STTTTTTTZSCCCCCCCCCCCCAAAACCCCCCCCCCCCSZTTTTTTTA',  # 46 dark stone riser
        'ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ',  # 47 100% flush grounded plinth
    ]
    return dot.grid(rows, leg).img()


# ============================================================================
# 2. extra.gate.obsidian_3x2 — 3×2 흑요 마왕성 대성문 (48x32px, 3x2 tiles)
# ============================================================================
def cand_extra_gate_obsidian_3x2(pal=None):
    """48x32 Obsidian Citadel Iron Mega-Gate.

    Features:
      - Imposing dark charcoal-indigo pointed Gothic fortress arch with moonlit steel bevels
      - Gleaming steel portcullis bars & sharp spikes raised in the pointed upper arch
      - Dark iron-plated double doors with riveted cross-straps & bronze demon-ring knockers
      - Twin bright amber-gold flame torches mounted on the flanking obsidian piers
      - 100% flush grounded obsidian plinth at y=31 matching wall.castle.obsidian
    """
    leg = _legend(
        pal,
        # Moonlit steel & dark indigo-obsidian stone ramps (outer lit bevels use tones >= 2)
        I=('iron', 5),     # specular steel spike tip, rivet & gothic finial glint
        M=('iron', 4),     # moonlit steel arch chamfer & portcullis bar
        L=('iron', 3),     # mid steel molding & strap
        K=('iron', 2),     # dark steel bevel & door plate frame
        J=('iron', 1),     # dark forged iron door plate body
        V=('iron', 0),     # abyssal gatehouse cavern behind portcullis
        B=('slate', 2),    # glowing indigo-violet Gothic arch molding
        N=('slate', 1),    # dark charcoal-indigo obsidian block face
        U=('slate', 0),    # deep obsidian shadow block & recessed door coffer
        Q=('cobble', 3),   # cold slate-grey weathered pier highlight
        C=('cobble', 1),   # dark slate mortar bevel
        S=('stone', 0),    # dark stone plinth & inner shadow
        Z=('ashlar', 0),   # grounded obsidian base row (y=31)
        # Twin blazing amber-gold torches & bronze knockers
        O=('roof', 4),     # bright amber-gold flame core & knocker highlight
        Y=('roof', 3),     # rich amber flame body & bronze ring
        P=('roof', 2),     # warm amber bounce glow on obsidian pier
        R=('roof', 1),     # crimson flame tip & dark ember crest
    )

    rows = [
        # y=00..09: Pointed Gothic obsidian-steel arch crown & horned keystone
        '......................LBBK......................',  # 00 sharp Gothic spirelet tip
        '.................MMMBBIYYIBBMMM.................',  # 01 moonlit steel finial & crest
        '..............MMMBBNNKRYYRKNNBBMMM..............',  # 02
        '...........MMMBBNNKKUURYYRUUKKNNBBMMM...........',  # 03
        '.........MMBBNNKKUUSSVVMMVVSSUUKKNNBBMM.........',  # 04
        '.......MMBBNKKUSSVVIMVVMLVVMIVVSSUKKNBBMM.......',  # 05
        '.....MMBBNKKUSSVVIMLVVVMLVVVLMIVVSSUKKNBBMK.....',  # 06
        '....MBBNKKUSSVVIMLVVMLVMLVMLVVLMIVVSSUKKNBBK....',  # 07
        '...MBBNKUSSVVIMMMMMMMMMMMMMMMMMMMMIVVSSUKNBBK...',  # 08
        '..MBBNKUSVVLLLLLLLLLLLLLLLLLLLLLLLLLLVVSUKNBBK..',  # 09
        # y=10..17: Steel portcullis bars + spikes + twin blazing amber-gold pier torches
        '.MQQNKUSVVMLVVIMLVVVVMLVVVVMLIVVLMVVVVSUKNNQKK..'.replace('KK..', 'QK.'),  # 10 fix width below
    ]
    rows = [
        # y=00..09: Steep pointed Gothic obsidian-steel arch crown & horned keystone
        '......................LBBK......................',  # 00 sharp Gothic spirelet tip
        '....................MMIOOIMM....................',  # 01 horned steel & gold finial
        '.................MMMBBKYYKBBMMM.................',  # 02
        '..............MMMBBNNKRYYRKNNBBMMM..............',  # 03
        '............MMBBNNKKUURYYRUUKKNNBBMM............',  # 04
        '..........MMBBNKKUSSVVIMMIVVSSUKKNBBMM..........',  # 05
        '........MMBBNKKUSSVVIMLVVLIMVVSSUKKNBBMM........',  # 06
        '......MMBBNKKUSSVVIMLVVMLVVLIMVVSSUKKNBBMK......',  # 07
        '....MMBBNKUSSVVIIMMMMMMMMMMMMMMIIVVSSUKNBBMK....',  # 08
        '..MMBBNKUSVVLLLLLLLLLLLLLLLLLLLLLLLLVVSUKNBBKK..',  # 09
        # y=10..16: Gleaming steel portcullis & twin pier flame torches
        '.MQQNKUSVVMLVVVVMLVVVVIMIVVVVLMVVVVLMVVSUKNQQKK.',  # 10
        '.MQPRRUSVVIMMMMMMMMMMMMMMMMMMMMMMMMMMIVSURRPQKK.',  # 11 crimson torch flame tips
        'MMBPOOYKSVLLLLLLLLLLLLLLLLLLLLLLLLLLLLVSKYOOPBKK',  # 12 bright gold-amber torch flames
        'MBPOOOYKSVVMLVVVVMLVVVVMLMVVVVLMVVVVLMVVSKOOOPBK',  # 13 blazing flame cores
        'MBPYOOYPSVVIJVVVVIJVVVVIJIVVVVJIVVVVJIVVSPYOOYBK',  # 14 amber glow + spike shafts
        'MNNKMMKKSVVVIVVVVVIVVVVVIVVVVVVIVVVVVIVVSKKMMKNK',  # 15 iron torch bowls + steel teeth
        'MNNKJLKSSUUUUUUUUUUUUUVVVUUUUUUUUUUUUUSSKLJKNNKK',  # 16 heavy lintel shadow over iron doors
        # y=17..25: Dark iron-plated double doors with riveted steel straps & knockers
        'MNNKLLKSSKIMMMMMMMMMMMVVVMMMMMMMMMMMIKSSKLLKNNKK',  # 17 upper riveted steel strap hinge
        'MUUUUUUSSKLLLLLLILLLLLVVVLLLLLILLLLLLKSSUUUUUUKK',  # 18
        'MBBNNNNSSKJJUUJJJJUUJJVVVJJUUJJJJUUJJKSSNNNNBBKK',  # 19 dark iron-plated recessed coffers
        'MNNNNUUSSKJJUUJOOJUUJJVVVJJUUJOOJUUJJKSSUUNNNNKK',  # 20 twin bronze/gold ring knockers
        'MUUUUUUSSKJJUUJYYJUUJJVVVJJUUJYYJUUJJKSSUUUUUUKK',  # 21
        'MQQNNNNSSKIMMMKYYKMMMMVVVMMMMKYYKMMMIKSSNNNNQQKK',  # 22 middle riveted steel cross-bar
        'MNNNNUUSSKLLLLLLLLLLLLVVVLLLLLLLLLLLLKSSUUNNNNKK',  # 23
        'MUUUUUUSSKJJUUJJJJUUJJVVVJJUUJJJJUUJJKSSUUUUUUKK',  # 24
        'MUUUUUUSSKJJUUJJJJUUJJVVVJJUUJJJJUUJJKSSUUUUUUKK',  # 25
        # y=26..31: Grounded obsidian-slate plinth & iron threshold (matches wall.castle.obsidian)
        'MKKKKKKSSKIMMMMMMMMMMMVVVMMMMMMMMMMMIKSSKKKKKKSS',  # 26 water-table steel bevel
        'MSSSSSSUUKLLLLLLLLLLLLVVVLLLLLLLLLLLLKUUSSSSSSSS',  # 27
        'UUUUUUUUUSSSSSSSSSSSSSVVVSSSSSSSSSSSSSUUUUUUUUUU',  # 28
        'SSSSSSSSSKMMMMMMMMMMMMMMMMMMMMMMMMMMMKSsssssssss'.replace('s', 'S'),  # 29 obsidian step tread
        'ZZZZZZZZZSSSSSSSSSSSSSSSSSSSSSSSSSSSSSZZZZZZZZZZ',  # 30 dark riser
        'ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ',  # 31 100% flush grounded base
    ]
    return dot.grid(rows, leg).img()


# ============================================================================
# 3. extra.gate.cathedral_3x2 — 3×2 고딕 대성당 3연 아치 대문 (48x32px, 3x2 tiles)
# ============================================================================
def cand_extra_gate_cathedral_3x2(pal=None):
    """48x32 Gothic Cathedral Triple-Arch Portal.

    Features:
      - Monumental pale carved cathedral limestone pointed arch surround & twin side lancets
      - Recessed carved tympanum with royal cobalt-blue & radiant gold trefoil
      - Central carved stone trumeau pillar splitting wide bronze-studded dark-oak cathedral doors
      - Wide 3-step pale limestone entry stairs grounded 100% flush at y=31
    """
    leg = _legend(
        pal,
        # Pale carved cathedral limestone & ashlar ramps
        W=('plaster', 4),  # crisp sunlit pinnacle & crocket specular highlight
        H=('stone', 5),    # sunlit pale carved limestone archivolt
        G=('stone', 4),    # pale dressed cathedral stone
        F=('ashlar', 5),   # mid-light limestone shaft & step face
        E=('stone', 3),    # shaded colonnette shaft & step bevel
        C=('stone', 2),    # recessed Gothic archivolt shadow groove
        A=('ashlar', 1),   # deep portal jamb shadow & lower riser
        Z=('ashlar', 0),   # grounded cathedral plinth base (y=31)
        # Royal blue & gold carved tympanum & side lancet stained glass
        O=('roof', 4),     # radiant golden trefoil & bronze stud highlight
        Y=('roof', 3),     # burnished gilt trefoil bevel & bronze hinge scrollwork
        P=('roof', 2),     # warm bronze trim shadow
        K=('slate', 3),    # luminous sky-sapphire stained-glass highlight
        B=('slate', 2),    # royal cobalt-sapphire tympanum field
        N=('slate', 1),    # deep indigo-blue recessed tympanum
        U=('slate', 0),    # dark lead-came & deep lancet niche border
        # Wide bronze-studded dark-oak double cathedral doors
        D=('timber', 0),   # deep door-jamb & center-leaf reveal
        J=('wood', 1),     # dark oak panel shadow
        M=('wood', 2),     # mid-dark oak door stile
        Q=('wood', 3),     # warm carved oak door leaf
        L=('wood', 4),     # sunlit oak panel highlight
        X=('wood', 6),     # warm bronze-lit oak molding
    )

    def _sym48(left24: str, swap: dict[str, str] | None = None) -> str:
        assert len(left24) == 24, f"Expected 24 chars, got {len(left24)}: {left24!r}"
        s = swap or {}
        return left24 + ''.join(s.get(c, c) for c in reversed(left24))

    # Mathematically exact mirror around x=23.5:
    # - Centered 2px trumeau (x=23..24), equal 7px oak leaves (x=16..22 & x=25..31)
    # - Aligned side lancets (x=5..9 & x=38..42) & spirelets (x=5..9 & x=38..42)
    # - Opaque pale cathedral limestone spandrels on y=1..8 (zero host-wall bleed)
    sw = {'W': 'H', 'H': 'G'}
    rows = [
        # y=00..05: Transparent eave seam + opaque limestone spandrels framing central wimperg & twin spirelets
        _sym48('........................', sw),  # 00 transparent eave shadow seam
        _sym48('.......GGFFFFFFGGGGWWHHH', sw),  # 01 pale cathedral limestone backing + central finial
        _sym48('.....GWWHHFFFFFGGWWHHGGG', sw),  # 02 twin spirelets (x=6..8 & x=39..41) + central wimperg
        _sym48('...FFWHHGGFFFFFWWHHGGFOO', sw),  # 03
        _sym48('..GGWHGGFGCGGGWHHGFFCHOO', sw),  # 04
        _sym48('..GWHGFFEFGCGHWHGFECHGGG', sw),  # 05
        # y=06..13: Triple-stepped limestone archivolts + royal blue & gold trefoil tympanum + aligned side lancets
        _sym48('GGWHGFECCEFGWHGFECGHUNBB', sw),  # 06
        _sym48('GWHGFECCHHEFGHGFECGHUNBO', sw),  # 07
        _sym48('GWHFECGGHGEFGFECCGHUNBOO', sw),  # 08
        _sym48('WHGFEUNNNHCEFFECCGHUNBYY', sw),  # 09 upper side lancets x=5..9 & x=38..42!
        _sym48('WHFECUBOBHCEEECCGHUNBYOY', sw),  # 10
        _sym48('WHFECNKBKHCEECCGHUNBBOOO', sw),  # 11
        _sym48('WHFECNBBBHCEECGHUNBBBYYY', sw),  # 12
        _sym48('WHFECUNNNHCEECGHUUUUUUUU', sw),  # 13
        # y=14..27: Molded stone lintel, strictly centered 2px trumeau (x=23..24) & bronze-studded oak double doors
        _sym48('WHGFFHHHHHCEECGHHHHHHHHH', sw),  # 14 carved stone lintel
        _sym48('WHGGGEEEEECEECDDDDDDDGHH', sw),  # 15 centered trumeau capital (x=23..24)
        _sym48('WHFECUNBBUCEECDJYYYYQHGW', sw),  # 16 upper bronze scroll hinges + lower side lancets (x=5..9 & x=38..42)
        _sym48('WHFECNKBBUCEECDJOLLQLHGG', sw),  # 17
        _sym48('WHFECNBBBUCEECDJMLLQLFEE', sw),  # 18
        _sym48('WHFECNKBBUCEECDJMLLQLFEE', sw),  # 19
        _sym48('WHFECNBBBUCEECDJYYYYQHGG', sw),  # 20 middle bronze strap + studs
        _sym48('WHFECUUUUUCEECDJMLLQOFEE', sw),  # 21 bronze ring handles flanking trumeau
        _sym48('WHGFFHHHHHCEECDJMLLQYFEE', sw),  # 22
        _sym48('WHGGGFFFFFCEECDJMLLQLFEE', sw),  # 23
        _sym48('WHGFFEEEEEEEECDJYYYYQHGG', sw),  # 24 lower bronze strap band
        _sym48('WHFFEEEEEEEEECDJMLLQLFEE', sw),  # 25
        _sym48('WHHHHHHHHHCEECDJMJJQJHGG', sw),  # 26 water-table molding
        _sym48('WGGGGGGGGGCEECDDDDDDDGGG', sw),  # 27 doorway threshold recess
        # y=28..31: Wide 3-step pale cathedral limestone entry stairs grounded 100% flush
        _sym48('HFFFFFFEEECHHHHHHHHHHHHH', sw),  # 28 top wide sunlit limestone step tread
        _sym48('HEEEEECCCCGGGGGGGGGGGGGG', sw),  # 29 middle wide limestone step tread
        _sym48('AAAAAAACCCFFFFFFFFFFFFFF', sw),  # 30 lower step tread & flanking plinths
        _sym48('ZZZZZZZZZZAAAAAAAAAAAAAA', sw),  # 31 100% flush grounded base
    ]
    return dot.grid(rows, leg).img()


# ============================================================================
# 4. extra.gate.guild_arch_2x2 — 2×2 상인 길드·여관 마차 대문 (32x32px, 2x2 tiles)
# ============================================================================
def cand_extra_gate_guild_arch_2x2(pal=None):
    """32x32 Guild Carriage Archway Portal.

    Features:
      - Wide dressed limestone keystone arch with alternating quoin jambs
      - Warm lantern-lit glazed fanlight transom grille in the upper arch
      - Handsome paneled double oak carriage doors with forged-iron strap hinges & brass ring handles
      - Clean worn limestone carriage threshold & wheel-guard spurs flush at y=31
    """
    leg = _legend(
        pal,
        # Dressed limestone keystone arch & wheel-guard jambs
        H=('stone', 5),    # sunlit pale dressed limestone highlight
        G=('stone', 4),    # pale dressed limestone face
        F=('ashlar', 5),   # mid-pale limestone quoin
        E=('stone', 3),    # shaded limestone bevel
        C=('stone', 2),    # cool stone joint & outer right bevel
        T=('stone', 1),    # dark stone spur shadow
        S=('stone', 0),    # grounded stone base row (y=31)
        # Gilt keystone crest, lantern fanlight & brass ring handles
        O=('roof', 4),     # bright brass ring handle & warm fanlight lantern core
        Y=('roof', 3),     # burnished gilt keystone emblem & warm amber glow
        P=('roof', 2),     # shaded bronze fanlight rim
        # Indigo glazed fanlight reflections
        K=('slate', 3),    # sky catchlight in arched fanlight
        B=('slate', 2),    # mid indigo glass
        N=('slate', 1),    # dark indigo glass
        U=('slate', 0),    # deep fanlight frame recess
        # Paneled double oak carriage doors & forged-iron strap hinges
        D=('timber', 1),   # dark oak center seam & deep frame reveal
        W=('wood', 1),     # dark oak panel shadow
        M=('wood', 2),     # mid-dark oak stile
        Q=('wood', 3),     # warm seasoned oak rail/stile
        L=('wood', 4),     # lit oak raised panel
        X=('wood', 6),     # sunlit top-left oak panel bevel
        J=('iron', 1),     # dark forged iron hinge shadow
        I=('iron', 4),     # sunlit wrought-iron strap hinge
        V=('iron', 5),     # steel hinge rivet glint
    )

    rows = [
        # y=00..06: Wide dressed limestone keystone arch (fill <=93%, wide crown prevents host lintel bleed!)
        '................................',  # 00 transparent top seam
        '......HHHHGGGGHOOHGGGGCCCC......',  # 01 sunlit keystone & wide arch crown
        '....HHGGGGFFEEHYOHEEFFGGGGCC....',  # 02
        '..HHGGGGFFECCCHYYHCCCEFFGGGGCC..',  # 03
        '.HGGGGFFECUUUUUNNUUUUUCEFFGGGGC.',  # 04
        '.HGGFFECUNKBBNUOOUNBBKNUCEFGGGC.',  # 05 fanlight transom glass + warm lantern glow
        'HHGFECGUNBBOOYOOOOYOOBBNUCEFGGCC',  # 06
        # y=07..10: Fanlight iron grille & carved oak transom bar
        'HHGFECUNBBOOOYYYYYYOOOBBNUCEFGCC',  # 07
        'HGGFECUUUUUUUUUUUUUUUUUUUUCEFGCC',  # 08
        'HGGGFECCCCCCCCCCCCCCCCCCCCEFFGCC',  # 09 stone/oak arch impost bar
        'HFFFFCDDDDDDDDDDDDDDDDDDDDCFFFGC',  # 10 deep doorway lintel shadow
        # y=11..25: Alternating limestone quoin jambs + paneled oak carriage doors + iron hinges
        'HGGGECDWMMMMMMDWWDMMMMMMWDCGGGEC',  # 11
        'HGGGECDMIVIIIIDWWDIIIIVIMDCEEGGC',  # 12 upper forged-iron strap hinges
        'HFFEECDWJJJJJJDWWDJJJJJJWDCEEFFC',  # 13
        'HCCCCCDWQXXXXQDWWDQXXXXQWDCCCCCC',  # 14 upper raised oak carriage panels
        'HGGGFFDWQLLLLQDWWDQLLLLQWDCFFGGC',  # 15
        'HGGGFFDWQLLLLQDWWDQLLLLQWDCFFGGC',  # 16
        'HGGGFFDWQWWWWQDWWDQWWWWQWDCFFGGC',  # 17
        'HFFEEEDWMMMMOODWWDOOMMMMWDCEEGGC',  # 18 twin gleaming brass ring handles
        'HCCCCCDWMMMMOYDWWDOYMMMMWDCCCCCC',  # 19
        'HGGGECDMIVIIIIDWWDIIIIVIMDCEEGGC',  # 20 lower forged-iron strap hinges
        'HGGGECDWJJJJJJDWWDJJJJJJWDCEEGGC',  # 21
        'HFFEECDWQXXXXQDWWDQXXXXQWDCEEFFC',  # 22 lower raised oak carriage panels
        'HCCCCCDWQLLLLQDWWDQLLLLQWDCCCCCC',  # 23
        'HGGGFFDWQLLLLQDWWDQLLLLQWDCFFGGC',  # 24
        'HGGGFFDWQWWWWQDWWDQWWWWQWDCFFGGC',  # 25
        # y=26..31: Wheel-guard stone spurs & clean worn limestone carriage threshold
        'HHGGFFDWWWWWWWDWWDWWWWWWWDFFGGCC',  # 26 aligns with wall.brick.red y=26 plinth top
        'HGGGFFCDDDDDDDDDDDDDDDDDDCFFGGEC',  # 27
        'HFFEEECGGGGGGGGGGGGGGGGGGCEEFFEC',  # 28 sunlit worn limestone threshold tread
        'HEEEECCEEEEEEEEEEEEEEEEEECCEEEEC',  # 29 middle threshold bevel
        'TTTTTTCCCCCCCCCCCCCCCCCCCCTTTTTT',  # 30 dark stone riser & wheel-guard base
        'SSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS',  # 31 100% flush grounded stone plinth
    ]
    return dot.grid(rows, leg).img()


# ============================================================================
# 5. extra.win.cathedral_rose_3x2 — 3×2 대성당 초대형 장미창 (48x32px, 3x2 tiles)
# ============================================================================
def cand_extra_win_cathedral_rose_3x2(pal=None):
    """48x32 Grand Gothic Stained-Glass Rose Window.

    Features:
      - Giant 24px-diameter circular wheel-tracery rose window centered at x=12..35, y=3..26
      - Glowing royal cobalt-sapphire stained glass (#201e45/#2e2b66/#5650b5/#cbc6e5)
      - Radiant 8-spoke golden wheel tracery (#f0df97/#c97a33) & ruby-crimson jewel cusps
      - Flanking slender pointed Gothic lancets inside a pale carved cathedral stone surround
      - Projecting molded limestone drip-sill & carved corbel brackets
    """
    leg = _legend(
        pal,
        # Pale carved cathedral stone arch & corbelled sill
        W=('plaster', 4),  # crisp specular stone finial & starlight catchlight
        H=('stone', 5),    # sunlit pale carved limestone arch & sill top
        G=('stone', 4),    # pale dressed cathedral stone
        F=('ashlar', 5),   # mid-light carved limestone
        E=('stone', 3),    # shaded stone molding & corbel side
        C=('stone', 2),    # recessed circular molding shadow
        A=('ashlar', 1),   # deep under-sill corbel shadow
        # Radiant golden wheel spokes & ruby jewel accents
        O=('roof', 4),     # radiant golden wheel hub, spokes & lancet trefoils
        Y=('roof', 3),     # warm burnished gold tracery ring
        R=('roof', 1),     # ruby-crimson stained-glass jewel petals
        # Royal cobalt-sapphire stained glass
        K=('slate', 3),    # luminous sky-sapphire stained-glass highlight
        B=('slate', 2),    # royal cobalt-sapphire stained glass
        N=('slate', 1),    # deep sapphire glass shade
        U=('slate', 0),    # dark lead-came tracery outline
    )

    def _sym48(left24: str, swap: dict[str, str] | None = None) -> str:
        assert len(left24) == 24, f"Expected 24 chars, got {len(left24)}: {left24!r}"
        s = swap or {}
        return left24 + ''.join(s.get(c, c) for c in reversed(left24))

    # Mathematically exact mirror around x=23.5:
    # - 24px circular rose wheel centered at x=12..35 (y=3..26) with full 'U' lead-came border
    # - Flanking side lancets strictly mirrored at x=5..8 & x=39..42
    # - Opaque pale cathedral limestone spandrels on y=1..8 (zero host-wall bleed)
    sw = {'H': 'G', 'G': 'F'}
    rows = [
        # y=00..08: Opaque pale cathedral limestone spandrels + hood-mold + upper arc of 24px rose window
        _sym48('........................', sw),  # 00 transparent eave shadow seam
        _sym48('GGGGGGGGGGGGGGGHHHHGGGGG', sw),  # 01 opaque limestone backing (zero host bleed!)
        _sym48('GGGGGGGGGGGGHHHGGGGFFFFF', sw),  # 02
        _sym48('GGGGGGGGGGHHGGGFFHHHHUUU', sw),  # 03 rose top rim y=3 (x=21..26)
        _sym48('GGGGGGGGHHGGFFHHUUUUNBBO', sw),  # 04 vertical top spoke
        _sym48('GGGGHHGGHGFFHUUUNBKKBBYO', sw),  # 05 side lancet finials appear
        _sym48('GGGHGGCGHFFHUNBBYOOBBBBO', sw),  # 06 45-deg diagonal spoke starts
        _sym48('GGHGFFCGHFHUNBKKBYOBBKKO', sw),  # 07
        _sym48('GHGFEECGHFHUNBBBBBYOYYYY', sw),  # 08 inner golden tracery ring top
        # y=09..20: True 8-spoke wheel-tracery rose + twin pointed Gothic side lancets (x=5..8 & x=39..42!)
        _sym48('GHGFECGGHFHUNBKKBBYOYKBO', sw),  # 09
        _sym48('HHGFEUUUHFHUNBBBBYOBBRRO', sw),  # 10 lancet pointed arches start (x=5..8 & x=39..42)
        _sym48('HGGFEUOOGHUNBKKBYOBBROOO', sw),  # 11
        _sym48('HGFEUYYUGHUNBBBBYOBBBOOO', sw),  # 12
        _sym48('HGFEUKBUGHUNBBBBBYYYYOWW', sw),  # 13 crisp 2px horizontal golden spoke!
        _sym48('HGFEUBBUGHUNOOOOOOOOOOWW', sw),  # 14 24px rose center (y=14..15)
        _sym48('HGFEUBNUGHUNYYYYYYYYYOWW', sw),  # 15
        _sym48('HGFEUKBUGHUNBBBBYOBBBOOO', sw),  # 16
        _sym48('HGFENBBNGHUNBKKBYOBBROOO', sw),  # 17
        _sym48('HGFEYOONGHUNBBBBYOBBRROO', sw),  # 18 lancet transoms
        _sym48('HGFEUKBUGHUNBKKBBYOYKBOO', sw),  # 19
        _sym48('HGFEUBBUGHCUNBBBBBYOYYYY', sw),  # 20 exact lower wheel mirror!
        # y=21..26: Lower arc of 24px rose window & lancet bases (mathematically exact circle!)
        _sym48('HGFEUBNUGFFCUNBKKBYOBBKK', sw),  # 21
        _sym48('HGFEUNNUGFFCCUNBBYOOBBBB', sw),  # 22
        _sym48('HGFFCUUUGGFFCCUNBKKBBYOO', sw),  # 23
        _sym48('GHGGFFGGGGGGFFCCUUUNBBOO', sw),  # 24 exact bottom arc mirror (x=16..31)
        _sym48('GHGGGFFFFFFFFECCCUUUUNBB', sw),  # 25
        _sym48('GGHHGGGGFFFFFFEEECCCCUUU', sw),  # 26 rose bottom rim y=26 (x=21..26 -> exact center 23.5!)
        # y=27..31: Projecting pale limestone drip-sill & strictly symmetric carved Gothic corbels
        _sym48('.HHHHHHHHHHHHHHHHHHHHHHH', sw),  # 27 sunlit projecting stone sill top
        _sym48('.HGGGGGGGGGGGGGGGGGGGGGG', sw),  # 28 sill front face
        _sym48('..CCCCCCCCCCCCCCCCCCCCCC', sw),  # 29 under-sill drip shadow
        _sym48('...AAFFEC..AAFFEC....AAF', sw),  # 30 carved limestone corbel brackets (exact mirror!)
        _sym48('....AAAA....AAAA......AA', sw),  # 31 corbel drop shadows
    ]
    return dot.grid(rows, leg).img()


# ============================================================================
# 6. extra.win.arcane_orrery_3x2 — 3×2 마법 아카데미 천문 성좌창 (48x32px, 3x2 tiles)
# ============================================================================
def cand_extra_win_arcane_orrery_3x2(pal=None):
    """48x32 Grand Arcane Celestial Orrery Window.

    Features:
      - Wide dark-indigo & silver stone arch with sunlit silver-stone outer chamfers
      - Glowing golden astronomical astrolabe / armillary sphere rings over starry night glass
      - Flanking vertical glowing sapphire rune obelisk pillars (left & right)
      - Molded silver-limestone sill & arcane corbel brackets
    """
    leg = _legend(
        pal,
        # Silver-stone & dark-indigo arcane masonry ramps (outer lit bevels use tones >= 2)
        W=('plaster', 4),  # twinkling starlight & rune core glint
        H=('stone', 5),    # specular silver-stone capstone highlight
        G=('stone', 4),    # pale silver-stone sill & arch highlight
        I=('iron', 5),     # gleaming silver arch chamfer & rune pillar trim
        M=('iron', 4),     # mid-light silver stone face
        L=('iron', 3),     # cool silver-slate bevel
        K=('iron', 2),     # shaded silver-iron recess
        S=('stone', 0),    # deep under-sill & inner frame shadow
        # Cosmos stained glass & glowing sapphire runes
        Q=('slate', 3),    # glowing pale-sapphire rune & constellation star
        B=('slate', 2),    # luminous arcane sapphire aura & arch trim
        N=('slate', 1),    # deep twilight-indigo stone & nebula glass
        U=('slate', 0),    # deep starry midnight cosmos glass
        # Golden astronomical astrolabe / celestial orrery rings
        O=('roof', 4),     # radiant gold sun orb, ecliptic ring & alidade
        Y=('roof', 3),     # burnished brass-gold meridian ring
        P=('roof', 2),     # shaded bronze ring & bezel
        R=('roof', 1),     # crimson-mars planetary orb accent
    )

    def _sym48(left24: str, swap: dict[str, str] | None = None) -> str:
        assert len(left24) == 24, f"Expected 24 chars, got {len(left24)}: {left24!r}"
        s = swap or {}
        return left24 + ''.join(s.get(c, c) for c in reversed(left24))

    # Mathematically exact mirror around x=23.5 (equal pillar widths on left & right, symmetric corbels & arch)
    sw = {'I': 'M', 'M': 'L'}
    rows = [
        # y=00..06: Transparent eave seam + sunlit silver-indigo arcane arch & sapphire-gold keystone
        _sym48('........................', sw),  # 00 transparent eave shadow seam
        _sym48('....MMMMMMMMMMIIIIMMMBQO', sw),  # 01 lit silver cornice edge (OUTLINE <= 50%!)
        _sym48('..LLBBBBBBBIIIMMMBNNNKBO', sw),  # 02
        _sym48('.LBBBBBBBIIMMBNNKKUUUYYY', sw),  # 03
        _sym48('.LBBBBBIIMBNNKUUUUBBQOOO', sw),  # 04 orrery outer golden ring top
        _sym48('.LBBIIKIMBNKUUUWUUNBOOYU', sw),  # 05 closed 1px finial gap at x=6, 41!
        _sym48('.LBIOOIMBNKUUBUUUNBOYUUU', sw),  # 06 golden rune-pillar caps
        # y=07..24: Celestial sphere / astrolabe window + equal-width glowing sapphire rune pillars
        _sym48('.LIMBBMBNKUUUWUUNBOYUUWU', sw),  # 07
        _sym48('.IIMNNMBNKUUUUUUBOYUUUYY', sw),  # 08 inner tilted zodiac ring top
        _sym48('.IMNQQNMNKUUQUUBOYUUYYUU', sw),  # 09 glowing sapphire runes start
        _sym48('IIMNBQBNMKUUUUUBOYUYYUUO', sw),  # 10
        _sym48('IMNNBWWBNKUUUUBOYUYYUUBO', sw),  # 11
        _sym48('IMNNBQBNNKUUWUBOYUYUUUOO', sw),  # 12
        _sym48('IMNNBBBNNKUUUUBOYOYUUUOW', sw),  # 13 blazing golden sun at orrery hub!
        _sym48('IMNNOOONNKUUUUOOOOOOOOOW', sw),  # 14 horizontal golden equatorial bar
        _sym48('IMNNBQBNNKUUUUYYYYYYYYYO', sw),  # 15
        _sym48('IMNNBWWBNKUUUUBOYOYUUUOO', sw),  # 16
        _sym48('IMNNBQBNNKUUQUBOYUYUUUBO', sw),  # 17
        _sym48('IMNNBBBNNKUUUUBOYUYYUUUR', sw),  # 18 crimson planetary orb on ring
        _sym48('IMNNQQNNMKUUUUUBOYUYYUUU', sw),  # 19
        _sym48('IIMNBQBNMKUUWUUBOYUUUYYY', sw),  # 20
        _sym48('.IMNBBNNMKUUUUUUNBOYUUUU', sw),  # 21
        _sym48('.IIMNNNNMMKUUQUUNBBOYUUU', sw),  # 22
        _sym48('..IMMMMMMMKUUUUUUUNBBOOO', sw),  # 23 exact '..' L/R!
        _sym48('..IILLLLLLKKUUUUUUUUUYYY', sw),  # 24
        # y=25..31: Silver-stone arcane sill, rune plinths & strictly symmetric 4x 5px corbels!
        _sym48('..IIHHHHHHHHIIIIIIIIIIII', sw),  # 25 sunlit silver-stone sill top
        _sym48('..IIGGGGGGGGMMMMMMMMMMMM', sw),  # 26
        _sym48('...KKKKKKKKKLLLLLLLLLLLL', sw),  # 27
        _sym48('...SSSSSSSSSSSSSSSSSSSSS', sw),  # 28 under-sill shadow
        _sym48('......NNMLK....NNMLK....', sw),  # 29 equal 5px corbels & equal 6px outer pads!
        _sym48('......NNBQK....NNBQK....', sw),  # 30 glowing rune-tip corbel drops
        _sym48('.......SSS......SSS.....', sw),  # 31 symmetric corbel drop shadows
    ]
    return dot.grid(rows, leg).img()


# ============================================================================
# 7. extra.win.guild_bay_2x2 — 2×2 튜더·벽돌 오리엘 돌출창 (32x32px, 2x2 tiles)
# ============================================================================
def cand_extra_win_guild_bay_2x2(pal=None):
    """32x32 Wide Merchant/Tudor Oriel Bay Window.

    Features:
      - Projecting 3-facet canted lead-and-oak cornice hood (3/4 top-down visible roof band!)
      - 3 tall multi-pane leaded glass bays (angled left/right bays + wide central bay)
      - Indigo night-glass upper transoms + warm golden lantern glow in lower casements
      - Crisp dark-oak timber mullions & pale limestone sill with 3 carved stone corbels
    """
    leg = _legend(
        pal,
        # Lead/slate cornice roof & pale limestone corbelled sill
        H=('stone', 5),    # sunlit pale limestone sill highlight
        G=('stone', 4),    # pale dressed limestone sill & corbel face
        F=('ashlar', 5),   # mid-pale stone corbel bevel
        E=('stone', 3),    # shaded limestone corbel side
        C=('stone', 2),    # cool stone under-sill shadow
        S=('stone', 1),    # dark corbel drop shadow
        I=('iron', 5),     # sunlit canted lead bay-roof highlight
        M=('iron', 4),     # mid-light lead bay-roof slope
        L=('iron', 3),     # shaded right-facet lead bay-roof slope
        K=('iron', 2),     # lead roof eave lip
        # Crisp dark-oak timber mullions, cornice & transoms
        X=('wood', 6),     # sunlit oak cornice & left mullion bevel
        V=('wood', 5),     # warm lit oak timber frame
        Q=('wood', 3),     # mid seasoned oak mullion
        W=('wood', 2),     # shaded right oak mullion
        D=('timber', 1),   # deep under-cornice & casement reveal shadow
        # Leaded glass: indigo sky reflections + warm merchant-lantern interior glow
        P=('plaster', 4),  # crisp specular diamond-pane glint
        Z=('slate', 3),    # luminous sky-blue leaded pane reflection
        B=('slate', 2),    # mid indigo leaded glass
        N=('slate', 1),    # deep indigo night glass
        U=('slate', 0),    # dark lead-came lattice line
        O=('roof', 4),     # bright golden lantern core glow
        Y=('roof', 3),     # rich warm amber lantern glass
        R=('roof', 2),     # warm russet-amber outer pane glow
    )

    # Strictly symmetric 32x32 Oriel Bay Window around x=15.5:
    # - Equal L/R roof pads (4/3/2/1/1 dots) covering upper-right Tudor plaster bleed completely
    # - Centered 3-bay panes: left 6px (x=3..8), center 8px (x=12..19), right 6px (x=23..28)
    # - Symmetric 3 stone corbels at x=4..7, x=14..17, x=24..27 (4px outer pads, 6px gaps!)
    rows = [
        # y=00..05: Strictly symmetric 3-facet canted lead bay roof & molded dark-oak cornice
        '....IIIIIIIIIIMMMMLLLLLLLLLL....',  # 00 equal 4px L/R pads
        '...IIIMMMMMMMMIIIILLLLLLLLKKK...',  # 01 equal 3px L/R pads
        '..IIMMMMMMIIIIIIIIIILLLLLLKKKK..',  # 02 equal 2px L/R pads
        '.IIMMMMMIIIIIIIIIIIIIILLLLKKKKK.',  # 03 equal 1px L/R pads (covers upper-right bleed!)
        '.KKKKKKKKKIIIIIIIIIIIIKKKKKKKKK.',  # 04 symmetric eave lip
        '.VXXXXXXXXVXXXXXXXXXXVWWWWWWWWD.',  # 05 molded oak cornice beam (10+10+10 symmetric!)
        # y=06..13: Upper leaded diamond-pane transoms across 3 centered bays (6px / 8px / 6px)
        '.VDDDDDDDDVDDDDDDDDDDVDDDDDDDWD.',  # 06 under-cornice shadow
        '.VQUNBNUQQVXUUNBBNUUXVWQUNBNUWD.',  # 07
        '.VQNBZBNQQVXNBZPPZBNXVWQNBZBNWD.',  # 08 specular sky glints on 3 facets
        '.VQUZBZUQQVXUZBBBBZUXVWQUZBZUWD.',  # 09 leaded diamond cames
        '.VQNBZBNQQVXNBBBBBBNXVWQNBZBNWD.',  # 10
        '.VQUNBNUQQVXUNBYYBNUXVWQUNBNUWD.',  # 11 warm hint rising in center bay
        '.VQNNNNNQQVXNNYYYYNNXVWQNNNNNWD.',  # 12
        '.VXXXXXXXXVXXXXXXXXXXVWWWWWWWWD.',  # 13 horizontal dark-oak transom bar
        # y=14..24: Tall lower casements glowing with warm golden merchant-lantern light
        '.VDDDDDDDDVDDDDDDDDDDVDDDDDDDWD.',  # 14 transom shadow
        '.VQUNBNUQQVXUUNBBNUUXVWQUNBNUWD.',  # 15 indigo upper-pane reflections
        '.VQNBRRNQQVXNBRYYYRNXVWQNBRRNWD.',  # 16
        '.VQURYYUQQVXURYOOOYUXVWQURYYUWD.',  # 17 leaded muntin bar + golden glow
        '.VQRYOOYQQVXRYOOOOOYXVWQRYOOYWD.',  # 18 bright lantern cores in all 3 bays!
        '.VQRYOOYQQVXRYOOOOOYXVWQRYOOYWD.',  # 19
        '.VQURYYUQQVXURYOOOYUXVWQURYYUWD.',  # 20 lower leaded muntin bar
        '.VQRRRRRQQVXRRYYYYYRXVWQRRRRRWD.',  # 21
        '.VQUUUUUQQVXUUUUUUUUXVWQUUUUUWD.',  # 22 bottom casement lead sill
        '.VQQQQQQQQVXQQQQQQQQXVWQQQQQQWD.',  # 23 oak window board
        '.VDDDDDDDDVDDDDDDDDDDVDDDDDDDWD.',  # 24 oak apron shadow
        # y=25..31: Projecting pale dressed limestone sill & strictly symmetric 3 carved corbels
        '.HHHHHHHHHHHHHHHHHHHHHHHHHHHHCC.',  # 25 sunlit projecting limestone sill
        '.HGGGGGGGGHHHHHHHHHHHHGGGGGGGCC.',  # 26 central facet sill steps forward symmetrically
        '..CCCCCCCCGGGGGGGGGGGGCCCCCCCC..',  # 27 molded stone apron
        '...CCCCCCCEEEEEEEEEEEECCCCCCC...',  # 28
        '....HGEC......HGEC......HGEC....',  # 29 3 strictly symmetric 4px limestone corbels!
        '....GFEC......GFEC......GFEC....',  # 30
        '.....SS........SS........SS.....',  # 31 symmetric corbel drop shadows
    ]
    return dot.grid(rows, leg).img()


# ============================================================================
# 8. extra.gate.arcane_3x2 — 3×2 마법 아카데미 성소 대포털 (48x32px, 3x2 tiles)
# ============================================================================
def cand_extra_gate_arcane_3x2(pal=None):
    """48x32 Arcane Observatory Indigo-Silver Sanctum Grand Portal (matches wall.arcane.rune!)."""
    leg = _legend(
        pal,
        W=('plaster', 4),  # crisp starlight glint
        H=('stone', 5),    # sunlit silver-stone arch & step highlight
        G=('stone', 4),    # pale silver-stone face
        I=('iron', 5),     # gleaming silver trim & rune pillar edge
        M=('iron', 4),     # mid-light silver stone
        L=('iron', 3),     # cool silver-slate bevel
        K=('iron', 2),     # shaded silver-iron recess
        S=('stone', 0),    # dark stone riser & threshold shadow
        Z=('ashlar', 0),   # grounded indigo-stone base row (y=31)
        Q=('slate', 3),    # glowing pale-sapphire rune & starlight
        B=('slate', 2),    # royal sapphire arcane aura
        N=('slate', 1),    # dark indigo-stone spandrel & door body
        U=('slate', 0),    # deep cosmos recess & door reveal
        O=('roof', 4),     # radiant golden mandala seal & keystone
        Y=('roof', 3),     # burnished gold trim & strap binding
        P=('roof', 2),     # shaded antique bronze
    )
    def _sym48(left24: str, swap: dict[str, str] | None = None) -> str:
        assert len(left24) == 24, f"Expected 24 chars, got {len(left24)}: {left24!r}"
        s = swap or {}
        return left24 + ''.join(s.get(c, c) for c in reversed(left24))

    # Mathematically exact mirror around x=23.5:
    # - Keystone (x=21..26), tympanum seal (x=20..27), door seal & twin jambs (x=0..5 & x=42..47) all 100% aligned!
    sw = {'I': 'M', 'M': 'L', 'H': 'G'}
    rows = [
        _sym48('........................', sw),  # 00 transparent top seam
        _sym48('.......MMMMMMIIIIMMMBQOO', sw),  # 01 lit silver cornice + strictly centered keystone (x=21..26!)
        _sym48('.....LLBBBBIIIMMMBNNNKBO', sw),  # 02
        _sym48('...LBBBBBIIMMBNNKKUUUBYY', sw),  # 03
        _sym48('..LBBBBIIMBNNKUUUBBQOOOO', sw),  # 04 pointed silver arch + mandala tympanum
        _sym48('.LBBBIIMBNNKUUBBQOOYYWWW', sw),  # 05
        _sym48('.LBBIIMBNNKUUUBQOYWUUUOO', sw),  # 06 radiant golden-sapphire sanctum seal (exact center!)
        _sym48('.LBIIMBNNKUUUBBOYWUUBBWW', sw),  # 07
        _sym48('.IIMBNNKUUUBBBYYYYYOOOWW', sw),  # 08 zero jog between keystone & seal!
        _sym48('IMNNKUUUUUUUUBBBBBBBYYYY', sw),  # 09 arched tympanum base
        _sym48('IMNNKHHHHHHHHHHHHHHHHHHH', sw),  # 10 carved silver-stone portal lintel
        _sym48('IMNNKUUUUUUUUUUUUUUUUUUU', sw),  # 11 lintel shadow
        _sym48('IMBQKUIIMMMYYMMMMMMMMMUU', sw),  # 12 symmetric twin rune jambs (x=5 & x=42 both 'U' reveal!)
        _sym48('IMQQKUILLLLOOLLLLLLLLLUU', sw),  # 13
        _sym48('IMBBKUNNNNBBBBNNNNNNNNUU', sw),  # 14 carved indigo double sanctum doors
        _sym48('IMNNKUNNNBQOOQBNNNNNNBUU', sw),  # 15 twin glowing astral door crests
        _sym48('IMNNKUNNNBWWWWBNNNNNBOOU', sw),  # 16 central glowing golden-sapphire seal!
        _sym48('IMBQKUNNNBQOOQBNNNNBYOWW', sw),  # 17
        _sym48('IMQQKUNNNNBBBBNNNNNBOOWW', sw),  # 18
        _sym48('HHGGKUNNNNNNNNNNNNNNBYOO', sw),  # 19 wall.arcane.rune horizontal rune band tie-in!
        _sym48('NBQBKUIIMMMYYMMMMMMMNBYY', sw),  # 20 glowing sapphire-gold jamb rune return!
        _sym48('NOYOKUILLLLOOLLLLLLLLLUU', sw),  # 21
        _sym48('NBQBKUNNNNNNNNNNNNNNNNUU', sw),  # 22
        _sym48('HHGGKUNNNNBBBBNNNNNNNNUU', sw),  # 23 lower silver rune-band border
        _sym48('IMNNKUNNNBQYYQBNNNNNNNUU', sw),  # 24
        _sym48('IMNNKUIIMMMYYMMMMMMMMMUU', sw),  # 25 lower silver-gold kick strap
        _sym48('IIHHKUUUUUUUUUUUUUUUUUUU', sw),  # 26 threshold recess + plinth align
        _sym48('IIGGKHHHHHHHHHHHHHHHHHHH', sw),  # 27 sunlit silver-stone top step
        _sym48('KKLLKGGGGGGGGGGGGGGGGGGG', sw),  # 28 middle silver-stone step
        _sym48('NNNNKMMMMMMMMMMMMMMMMMMM', sw),  # 29 lower indigo-silver step
        _sym48('SSSSSLLLLLLLLLLLLLLLLLLL', sw),  # 30 step riser shadow
        _sym48('ZZZZZZZZZZZZZZZZZZZZZZZZ', sw),  # 31 100% flush grounded base
    ]
    return dot.grid(rows, leg).img()


# ============================================================================
# Exported Item Schemas & Builders
# ============================================================================
GRAND_OPENINGS_FK_ITEMS = {
    'extra.gate.colossal_3x3': _opening_schema(
        'extra.gate.colossal_3x3',
        '초거대 3×3 성채 대성문 (Colossal Castle Drawbridge & Portcullis Mega-Gate)',
        (3, 3),
        True,
        '1층 성벽(wall.castle.mega_gate)과 2층 하단(wall.castle.buttress)에 걸치는 48×48(3×3칸) 초거대 성채 대성문. '
        '계단식 마름돌 아치와 왕실 문장 쐐기돌, 쇠창살 포트컬리스, 철제 징 박힌 참나무 도개교 쌍문, 양옆 황금 화로를 갖춘다.',
        [
            '48×48px(3×3칸) 크기로 상단 좌우 모서리는 투명(.) 처리되어 성벽 마름돌과 자연스럽게 합성된다',
            '하단 y=47 행이 전 폭 불투명 기단·문턱으로 땅에 100% 밀착된다',
            '포트컬리스 쇠창살·도개교 쌍문·좌우 황금 화로가 뚜렷이 읽힌다',
        ],
        ['stone', 'ashlar', 'cobble', 'iron', 'wood', 'timber', 'roof', 'slate'],
    ),
    'extra.gate.obsidian_3x2': _opening_schema(
        'extra.gate.obsidian_3x2',
        '3×2 흑요 마왕성 대성문 (Obsidian Citadel Iron Mega-Gate)',
        (3, 2),
        True,
        '흑요석 성벽(wall.castle.obsidian)용 48×32(3×2칸) 고딕 철제 대성문. '
        '짙은 남보라·흑철 첨두 아치와 은빛 강철 포트컬리스, 철판 보강 쌍문, 양옆 호박빛 황금 횃불을 갖춘다.',
        [
            '48×32px(3×2칸) 크기로 첨두 아치 바깥 위 모서리가 투명(.) 처리되어 흑요석 성벽과 매끄럽게 어우러진다',
            '하단 y=31 행이 흑요석 기단과 100% 일치하여 뜨지 않는다',
            '강철 포트컬리스 창살과 양옆 황금 횃불의 대비가 선명하다',
        ],
        ['iron', 'slate', 'cobble', 'stone', 'ashlar', 'roof'],
    ),
    'extra.gate.cathedral_3x2': _opening_schema(
        'extra.gate.cathedral_3x2',
        '3×2 고딕 대성당 3연 아치 대문 (Gothic Cathedral Triple-Arch Portal)',
        (3, 2),
        True,
        '고딕 대성당 1층(wall.cathedral.rose)용 48×32(3×2칸) 3연 첨두 아치 정문 포털. '
        '밝은 석회암 다중 아치볼트, 코발트·황금 삼엽 팀파눔, 중앙 트뤼모 석주와 청동 장식 참나무 쌍문, 넓은 석조 계단을 갖춘다.',
        [
            '48×32px(3×2칸) 크기로 박공·소첨탑 위 바깥 모서리가 투명(.) 처리되어 대성당 벽면과 자연스럽게 합성된다',
            '코발트·황금 팀파눔과 중앙 트뤼모 기둥, 3단 석조 계단이 선명하게 읽힌다',
            '하단 y=31 행이 대성당 기단과 100% 수평 밀착된다',
        ],
        ['stone', 'ashlar', 'cobble', 'plaster', 'slate', 'roof', 'wood', 'timber', 'shingle'],
    ),
    'extra.gate.guild_arch_2x2': _opening_schema(
        'extra.gate.guild_arch_2x2',
        '2×2 상인 길드·여관 마차 대문 (Guild Carriage Archway Portal)',
        (2, 2),
        True,
        '붉은 벽돌 길드 회관(wall.brick.red) 및 튜더 목조건물(wall.tudor.dark)용 32×32(2×2칸) 마차 아치 대문. '
        '밝은 석회암 쐐기돌 아치와 채광창, 철제 경첩·황동 고리 손잡이가 달린 참나무 패널 쌍문, 마차 보호석 문턱을 갖춘다.',
        [
            '32×32px(2×2칸) 크기로 둥근 석조 아치 바깥 위 귀퉁이가 투명(.) 처리되어 벽돌·회벽 위에 깔끔히 얹힌다',
            '참나무 패널 쌍문과 철제 스트랩 경첩·황동 링 손잡이가 또렷하다',
            '하단 y=31 석조 문턱이 지면 기단과 100% 밀착된다',
        ],
        ['stone', 'ashlar', 'cobble', 'wood', 'timber', 'shingle', 'iron', 'slate', 'roof'],
    ),
    'extra.win.cathedral_rose_3x2': _opening_schema(
        'extra.win.cathedral_rose_3x2',
        '3×2 대성당 초대형 장미창 (Grand Gothic Stained-Glass Rose Window)',
        (3, 2),
        False,
        '고딕 대성당 상층·클리어스토리(wall.cathedral.rose / .upper)용 48×32(3×2칸) 초대형 스테인드글라스 장미창. '
        '직경 24px 원형 황금 바퀴 트레이서리와 코발트·사파이어 색유리, 좌우 란셋 첨두창, 코벨 석조 창틀을 갖춘다.',
        [
            '중앙 직경 24px 원형 장미창의 황금 바퀴살과 사파이어 색유리가 선명하게 빛난다',
            '좌우 고딕 란셋창과 하단 돌출 석조 창턱 코벨이 입체적으로 표현된다',
            '외곽 투명 모서리를 통해 대성당 석재 벽면에 이질감 없이 매립된다',
        ],
        ['stone', 'ashlar', 'cobble', 'plaster', 'slate', 'roof'],
    ),
    'extra.win.arcane_orrery_3x2': _opening_schema(
        'extra.win.arcane_orrery_3x2',
        '3×2 마법 아카데미 천문 성좌창 (Grand Arcane Celestial Orrery Window)',
        (3, 2),
        False,
        '마법 아카데미·천문탑(wall.arcane.rune / .upper)용 48×32(3×2칸) 천문 혼천의·성좌 대창. '
        '남색·은빛 석조 아치 안에 황금 아스트롤라베 궤도환과 별빛 밤하늘 유리, 좌우 발광 사파이어 룬 기둥을 갖춘다.',
        [
            '밤하늘 유리 위의 황금 천문 궤도환·태양 중심구와 별자리가 한눈에 읽힌다',
            '좌우 수직 발광 사파이어 룬 오벨리스크 기둥과 은빛 석조 코벨 창턱이 조화를 이룬다',
            '상단·하단 바깥 투명 모서리로 마법 성벽 위에 자연스럽게 합성된다',
        ],
        ['slate', 'iron', 'stone', 'cobble', 'plaster', 'roof'],
    ),
    'extra.win.guild_bay_2x2': _opening_schema(
        'extra.win.guild_bay_2x2',
        '2×2 튜더·벽돌 오리엘 돌출창 (Wide Merchant/Tudor Oriel Bay Window)',
        (2, 2),
        False,
        '상인 길드·튜더 저택(wall.tudor.dark / wall.brick.red)용 32×32(2×2칸) 3면 돌출 오리엘 베이 윈도우. '
        '3/4 시점의 납 지붕 차양과 짙은 참나무 멀리언, 남색 밤하늘 반사 상부창과 따뜻한 황금 등불 빛 하부창, 석회암 코벨 받침을 갖춘다.',
        [
            '3칸 분할 다중 납유리 돌출창의 상부 남색 반사광과 하부 황금 등불 빛이 입체적이다',
            '상단 납 차양 지붕 윗면과 하단 3연 석회암 코벨 브래킷이 3/4 시점 돌출감을 살린다',
            '바깥 투명 모서리로 튜더 반목조·붉은 벽돌 벽면에 깔끔히 결합된다',
        ],
        ['stone', 'ashlar', 'cobble', 'iron', 'wood', 'timber', 'shingle', 'slate', 'roof', 'plaster'],
    ),
    'extra.gate.arcane_3x2': _opening_schema(
        'extra.gate.arcane_3x2',
        '3×2 마법 아카데미 성소 대포털 (Grand Arcane Sanctum Portal)',
        (3, 2),
        True,
        '마법 아카데미·천문탑 1층(wall.arcane.rune)용 48×32(3×2칸) 청석·은석 대포털. '
        '불투명 남색 스팬드럴과 사파이어·황금 룬 띠 연결부(y=19..23), 황금 성좌 팀파눔과 룬 봉인 쌍문, 3칸 은석 계단을 갖춘다.',
        [
            'wall.arcane.rune 의 암청색·은회색 석재 및 룬 띠(y=19..23)와 매끄럽게 결합된다',
            '하단 y=31 이 지면에 100% 밀착된다',
        ],
        ['slate', 'iron', 'stone', 'ashlar', 'cobble', 'plaster', 'roof'],
    ),
}

GRAND_OPENINGS_FK_BUILDERS = {
    'extra.gate.colossal_3x3': cand_extra_gate_colossal_3x3,
    'extra.gate.obsidian_3x2': cand_extra_gate_obsidian_3x2,
    'extra.gate.cathedral_3x2': cand_extra_gate_cathedral_3x2,
    'extra.gate.guild_arch_2x2': cand_extra_gate_guild_arch_2x2,
    'extra.win.cathedral_rose_3x2': cand_extra_win_cathedral_rose_3x2,
    'extra.win.arcane_orrery_3x2': cand_extra_win_arcane_orrery_3x2,
    'extra.win.guild_bay_2x2': cand_extra_win_guild_bay_2x2,
    'extra.gate.arcane_3x2': cand_extra_gate_arcane_3x2,
}


def render_preview_sheet(out_path: str | None = None) -> str:
    """Smoke-composite all 7 monumental openings onto their matching host walls at 3x (+ 1x) scale."""
    from PIL import Image, ImageDraw
    import assemble
    import kit_colossal_cathedral as k_colossal
    import patch_castle_walls as p_castle
    import patch_diverse_walls as p_diverse

    if out_path is None:
        out_path = os.path.join(
            dot.REPO,
            'qa-runs',
            'harnesses',
            'building-kit',
            'sixty-four-buildings',
            'preview_openings_fk.png',
        )
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)

    pal = dot.palette(THEME)
    built = {k: fn(pal) for k, fn in GRAND_OPENINGS_FK_BUILDERS.items()}

    # Load all matching host walls + roofs so we can run true assemble.py smoke composites!
    parts = {}
    for iid, sc in k_colossal.COLOSSAL_CATHEDRAL_ITEMS.items():
        parts[iid] = {'item': sc, 'img': k_colossal.COLOSSAL_CATHEDRAL_BUILDERS[iid](pal)}
    for iid, sc in p_castle.CASTLE_ITEMS.items():
        parts[iid] = {'item': sc, 'img': p_castle.CASTLE_BUILDERS[iid](pal)}
    for iid, entry in p_diverse.DIVERSE_ITEMS.items():
        if entry['theme'] == THEME:
            parts[iid] = {'item': entry['schema'], 'img': p_diverse.DIVERSE_BUILDERS[iid](pal)}
    for iid, sc in GRAND_OPENINGS_FK_ITEMS.items():
        parts[iid] = {'item': sc, 'img': built[iid]}

    # Load pitched roofs from style_r4 for cathedral & merchant guild facades
    r4_path = os.path.join(_BK_DIR, 'rounds', THEME, 'style_r4.py')
    if os.path.exists(r4_path):
        import importlib.util
        spec = importlib.util.spec_from_file_location('fk_r4_openings_preview', r4_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        seed_by_id = {it['id']: it for it in dot.seed(THEME)['items']}
        if 'roof.hip' in seed_by_id:
            for alias, fn_name in (
                ('roof.hip.slate_preview', 'cand_roof_hip_B'),
                ('roof.hip.tile_preview', 'cand_roof_hip_A'),
            ):
                if hasattr(mod, fn_name):
                    cv = getattr(mod, fn_name)()
                    if isinstance(cv, tuple):
                        cv = cv[0]
                    im_r = cv if isinstance(cv, Image.Image) else (cv.img() if callable(getattr(cv, 'img', None)) else cv.img)
                    parts[alias] = {'item': dict(seed_by_id['roof.hip'], id=alias), 'img': im_r}

    cath_roof = 'roof.hip.slate_preview' if 'roof.hip.slate_preview' in parts else 'roof.castle.crenel.grand'
    guild_roof = 'roof.hip.tile_preview' if 'roof.hip.tile_preview' in parts else cath_roof

    def checker_bg(im: Image.Image, pad: int = 4) -> Image.Image:
        bg = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (38, 42, 52, 255))
        dr = ImageDraw.Draw(bg)
        for gy in range(0, bg.height, 8):
            for gx in range(0, bg.width, 8):
                if ((gx // 8) + (gy // 8)) % 2 == 0:
                    dr.rectangle([gx, gy, gx + 7, gy + 7], fill=(50, 56, 68, 255))
        bg.alpha_composite(im, (pad, pad))
        return bg

    def grass_bg(im: Image.Image, pad: int = 4) -> Image.Image:
        g0 = _resolve_color(pal, 'grass', 1)
        g1 = _resolve_color(pal, 'grass', 2)
        bg = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (*g0, 255))
        dr = ImageDraw.Draw(bg)
        for gy in range(0, bg.height, 8):
            for gx in range(0, bg.width, 8):
                if ((gx // 8) + (gy // 8)) % 2 == 0:
                    dr.rectangle([gx, gy, gx + 7, gy + 7], fill=(*g1, 255))
        bg.alpha_composite(im, (pad, pad))
        return bg

    # Build 6 monumental facade assemblies via assemble.assemble() covering ALL 7 openings
    # AND all 6 target host walls (mega_gate, obsidian, cathedral.rose, arcane.rune, brick.red, tudor.dark)!
    facade_recipes = [
        (
            '1. Colossal Gatehouse (wall.castle.mega_gate + buttress)\n'
            '   extra.gate.colossal_3x3 (3x3) vs 1x2 slit',
            {
                'id': 'preview_colossal_gate',
                'title': 'Colossal Fortress Gatehouse',
                'use': 'home',
                'masses': [
                    {
                        'id': 'main', 'kind': 'ridge_side', 'cols': 7, 'storeys': 2, 'x': 0, 'depth': 0,
                        'roof': 'roof.castle.crenel.grand',
                        'walls': [
                            {'item': 'wall.castle.buttress', 'letters': 'L W M M M W R'},
                            {'item': 'wall.castle.mega_gate', 'letters': 'L W M D M W R'},
                        ],
                        # roof rh=3; 2F y=3..4, 1F y=5..6 -> at=[2, 4] spans lower 2F (y=4) + full 1F (y=5..6)!
                        'extras': [{'part': 'extra.gate.colossal_3x3', 'at': [2, 4], 'on': 'wall'}],
                    }
                ],
            },
        ),
        (
            '2. Obsidian Citadel (wall.castle.obsidian + upper)\n'
            '   extra.gate.obsidian_3x2 (3x2) vs 1x2 slit',
            {
                'id': 'preview_obsidian_gate',
                'title': 'Obsidian Citadel',
                'use': 'home',
                'masses': [
                    {
                        'id': 'main', 'kind': 'ridge_side', 'cols': 7, 'storeys': 2, 'x': 0, 'depth': 0,
                        'roof': 'roof.castle.crenel.dark',
                        'walls': [
                            {'item': 'wall.castle.obsidian.upper', 'letters': 'L W M M M W R'},
                            {'item': 'wall.castle.obsidian', 'letters': 'L W M D M W R'},
                        ],
                        'extras': [{'part': 'extra.gate.obsidian_3x2', 'at': [2, 5], 'on': 'wall'}],
                    }
                ],
            },
        ),
        (
            '3. Gothic Cathedral West Front (wall.cathedral.rose + upper)\n'
            '   extra.win.cathedral_rose_3x2 (3x2) + extra.gate.cathedral_3x2 (3x2)',
            {
                'id': 'preview_cathedral_portal_rose',
                'title': 'Gothic Cathedral West Front',
                'use': 'home',
                'masses': [
                    {
                        'id': 'nave', 'kind': 'ridge_side', 'cols': 7, 'storeys': 2, 'x': 0, 'depth': 0,
                        'roof': cath_roof,
                        'walls': [
                            {'item': 'wall.cathedral.rose.upper', 'letters': 'L W M W M W R'},
                            {'item': 'wall.cathedral.rose', 'letters': 'L W M D M W R'},
                        ],
                        'extras': [
                            {'part': 'extra.win.cathedral_rose_3x2', 'at': [2, 3], 'on': 'wall'},
                            {'part': 'extra.gate.cathedral_3x2', 'at': [2, 5], 'on': 'wall'},
                        ],
                    }
                ],
            },
        ),
        (
            '4. Arcane Observatory Sanctum (wall.arcane.rune + upper)\n'
            '   extra.win.arcane_orrery_3x2 (3x2) over 1F rune wall',
            {
                'id': 'preview_arcane_orrery',
                'title': 'Arcane Observatory Sanctum',
                'use': 'home',
                'masses': [
                    {
                        'id': 'sanctum', 'kind': 'ridge_side', 'cols': 7, 'storeys': 2, 'x': 0, 'depth': 0,
                        'roof': 'roof.castle.crenel.grand',
                        'walls': [
                            {'item': 'wall.arcane.rune.upper', 'letters': 'L W M M M W R'},
                            {'item': 'wall.arcane.rune', 'letters': 'L W M D M W R'},
                        ],
                        'extras': [
                            {'part': 'extra.win.arcane_orrery_3x2', 'at': [2, 3], 'on': 'wall'},
                        ],
                    }
                ],
            },
        ),
        (
            '5. Merchant Guildhall (1F wall.brick.red + 2F wall.tudor.dark)\n'
            '   extra.win.guild_bay_2x2 (2x2) + extra.gate.guild_arch_2x2 (2x2)',
            {
                'id': 'preview_guild_tudor_brick',
                'title': 'Merchant Guildhall',
                'use': 'home',
                'masses': [
                    {
                        'id': 'hall', 'kind': 'ridge_side', 'cols': 6, 'storeys': 2, 'x': 0, 'depth': 0,
                        'roof': guild_roof,
                        'walls': [
                            {'item': 'wall.tudor.dark', 'letters': 'L W M M W R'},
                            {'item': 'wall.brick.red', 'letters': 'L W D M W R'},
                        ],
                        'extras': [
                            {'part': 'extra.win.guild_bay_2x2', 'at': [2, 3], 'on': 'wall'},
                            {'part': 'extra.gate.guild_arch_2x2', 'at': [2, 5], 'on': 'wall'},
                        ],
                    }
                ],
            },
        ),
        (
            '6. Red-Brick & Tudor Cross-Host Check (2F brick.red.upper + 1F tudor.dark)\n'
            '   extra.win.guild_bay_2x2 on brick + extra.gate.guild_arch_2x2 on tudor',
            {
                'id': 'preview_brick_bay_tudor_gate',
                'title': 'Red-Brick & Tudor Cross Check',
                'use': 'home',
                'masses': [
                    {
                        'id': 'hall', 'kind': 'ridge_side', 'cols': 6, 'storeys': 2, 'x': 0, 'depth': 0,
                        'roof': guild_roof,
                        'walls': [
                            {'item': 'wall.brick.red.upper', 'letters': 'L W M M W R'},
                            {'item': 'wall.tudor.dark', 'letters': 'L W D M W R'},
                        ],
                        'extras': [
                            {'part': 'extra.win.guild_bay_2x2', 'at': [2, 3], 'on': 'wall'},
                            {'part': 'extra.gate.guild_arch_2x2', 'at': [2, 5], 'on': 'wall'},
                        ],
                    }
                ],
            },
        ),
    ]

    assembled_facades = []
    for label, rec in facade_recipes:
        r_h = parts[rec['masses'][0]['roof']]['item']['pieces'][0]['size'][1]
        # Adjust extra 'at' y-coordinates if roof height != 3
        if r_h != 3:
            delta = r_h - 3
            for ex in rec['masses'][0]['extras']:
                ex['at'] = [ex['at'][0], ex['at'][1] + delta]
        res = assemble.assemble(rec, parts, pal, THEME, require_gable_front=False, depth_ground=True)
        if res.get('img') is None:
            raise RuntimeError(f'Smoke assembly {rec["id"]} returned no image: {res["checks"]}')
        bad = [
            c for c in res['checks']
            if not c['ok'] and (c['code'] != 'A5' or 'extra.' in c['msg'])
        ]
        if bad:
            raise RuntimeError(f'Smoke assembly {rec["id"]} failed checks: {bad}')
        assembled_facades.append((label, res['img'].img()))

    # Layout generous 3x visual sheet:
    # Left column: all 7 isolated openings on checkerboard (3x + 1x) showing transparent arch silhouettes
    # Right 2 columns: 6 full 3x host-wall smoke assemblies showing jaw-dropping scale vs 1x2 windows/doors!
    W, H = 1660, 1340
    canvas = Image.new('RGBA', (W, H), (20, 23, 30, 255))
    dr = ImageDraw.Draw(canvas)
    dr.text(
        (24, 16),
        'MONUMENTAL MULTI-TILE DOORS & WINDOWS (3x3, 3x2, 2x2) - FANTASY-KINGDOM LOCKED PALETTE (53 COLORS, 3x PREVIEW)',
        fill=(240, 223, 151, 255),
    )

    cy = 50
    for idx, (iid, im) in enumerate(built.items(), 1):
        sc = GRAND_OPENINGS_FK_ITEMS[iid]
        tw, th = sc['size']
        dr.text(
            (24, cy),
            f'{idx}. {iid} ({im.width}x{im.height}px = {tw}x{th} tiles)',
            fill=(220, 230, 245, 255),
        )
        c3 = checker_bg(im, pad=4).resize(((im.width + 8) * 3, (im.height + 8) * 3), Image.NEAREST)
        c1 = checker_bg(im, pad=3)
        canvas.alpha_composite(c3, (24, cy + 18))
        dr.text((24 + c3.width + 12, cy + 22), '1x:', fill=(165, 178, 198, 255))
        canvas.alpha_composite(c1, (24 + c3.width + 12, cy + 38))
        cy += c3.height + 28

    # Place 6 full 3x host-wall smoke assemblies in 2 columns on the right
    col_xs = [460, 1060]
    row_ys = [50, 480, 910]
    for f_idx, (label, fim) in enumerate(assembled_facades):
        cx = col_xs[f_idx % 2]
        ry = row_ys[f_idx // 2]
        for li, line in enumerate(label.split('\n')):
            dr.text(
                (cx, ry + li * 15),
                line,
                fill=(240, 223, 151, 255) if li == 0 else (180, 196, 218, 255),
            )
        f3 = grass_bg(fim, pad=4).resize(((fim.width + 8) * 3, (fim.height + 8) * 3), Image.NEAREST)
        f1 = grass_bg(fim, pad=3)
        canvas.alpha_composite(f3, (cx, ry + 34))
        canvas.alpha_composite(f1, (cx + f3.width + 10, ry + 34))

    canvas.save(out_path)
    return out_path


if __name__ == '__main__':
    import numpy as np
    import gate

    pal_fk = dot.palette(THEME)
    built = {k: fn(pal_fk) for k, fn in GRAND_OPENINGS_FK_BUILDERS.items()}
    recolor_res = gate.check_recolor(built)
    fails_n = warns_n = 0
    for item_key, item_im in built.items():
        sc = GRAND_OPENINGS_FK_ITEMS[item_key]
        checks = gate.check_item(sc, item_im, pal_fk) + [
            gate.check_line_material(item_im, [], extra=sc['extraRamps'], pal=pal_fk),
            recolor_res[item_key],
        ]
        f_list = [c for c in checks if not c['ok'] and c['level'] == 'FAIL']
        w_list = [c for c in checks if not c['ok'] and c['level'] == 'WARN']
        fails_n += len(f_list)
        warns_n += len(w_list)
        a = np.array(item_im.convert('RGBA'))
        pure_black = int(((a[:, :, 0] == 0) & (a[:, :, 1] == 0) & (a[:, :, 2] == 0) & (a[:, :, 3] > 0)).sum())
        semi_px = int(((a[:, :, 3] > 0) & (a[:, :, 3] < 255)).sum())
        bad_pal, _ = gate.palette_bad(a, pal_fk)
        if item_key.startswith('extra.gate.'):
            assert bool((a[-1, :, 3] == 255).all()), f'{item_key}: bottom row y=H-1 must be 100% flush opaque!'
        print(
            f'{item_key:30s} {item_im.width}x{item_im.height} '
            f'fill={(a[:, :, 3] == 255).mean():.1%} '
            f'sha256={dot.image_hash(item_im)[:16]} '
            f'PASS={sum(1 for c in checks if c["ok"])}/{len(checks)} '
            f'FAIL={len(f_list)} WARN={len(w_list)} '
            f'black={pure_black} off_pal={len(bad_pal)} semi={semi_px}'
        )
        for bad_c in f_list + w_list:
            print('   !', bad_c)

    preview_file = render_preview_sheet()
    print(f'TOTAL: {len(built)} items | FAIL={fails_n} WARN={warns_n} | preview={preview_file}')
    raise SystemExit(1 if fails_n or warns_n else 0)
