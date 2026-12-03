"""building-kit beodeul-noble style-r7 후보 — 그리기 에이전트가 쓴다(행 문자열 손 도트, 팔레트 램프 글자만).

버들항 귀족 구역 · 화풍 판(줄 글자 A·B·C 가 곧 줄).
한 후보 키의 항목 전부를 같은 에이전트가 그린다. 함수는 (dot.Cv, meta) 를 돌려준다. meta 는 비어 있어도 된다. hex 색 금지.
"""
import dot

ROUND = 'style-r7'
WAVE = 'style'
NOTES = {}

# >>> cand_roof_gf_valley_A
def cand_roof_gf_valley_A():
    leg = dot.legend(
        'beodeul-noble',
        z=('roof', 0), a=('roof', 1), b=('roof', 2), c=('roof', 3), d=('roof', 4), e=('roof', 5),
    )
    # 15x2 (240x32): v4 (64x32), v5 (80x32), v6 (96x32) — 1px dark valley crease 'z' over main mansard, exact pantile alignment with roof.gf.slope
    v4 = (
        '...............................zz...............................',  # 00
        '..............................zezz..............................',  # 01
        '.............................zadzaz.............................',  # 02
        '............................zbcebzbz............................',  # 03
        '...........................zcbbebzbbz...........................',  # 04
        '..........................zbbbaezazzaz..........................',  # 05
        '.........................zbaaaadzzzzzaz.........................',  # 06
        '........................zcdccbcebzbbaabz........................',  # 07
        '.......................zcbbccbbebzbbaabbz.......................',  # 08
        '......................zbbccbbbaezazzaazzaz......................',  # 09
        '.....................zbaabbaaaadzzzzzzaazaz.....................',  # 10
        '....................zcdccbbccbcebzbbaabbaabz....................',  # 11
        '...................zcbbccbbccbbebzbbaabbaabbz...................',  # 12
        '..................zbbaabbccbbbaezazzaazzaazzaz..................',  # 13
        '.................zbaabbaabbaaaadzzzzzzaazzaazaz.................',  # 14
        '................zbbccbbccddccbcebzbbaabbaabbaabz................',  # 15
        '...............zcbbccbbccbbccbbebzbbaabbaabbaabbz...............',  # 16
        '..............zabccbbaabbccbbbaezazzaazzaazzaazaaz..............',  # 17
        '.............zababbaabbaabbaaaadzzzzzzaazzaazaazzaz.............',  # 18
        '............zcbccbbccddccbbccbcebzbbaabbaabbaabbbaaz............',  # 19
        '...........zbccbcbbccbbccbbccbbebzbbaabbaabbaabbbaabz...........',  # 20
        '..........zccbbabccbbaabbccbbbaezazzaazzaazzaazaazzaaz..........',  # 21
        '.........zabbaababbaabbaabbaaaadzzzzzzaazzaazaazzaazzaz.........',  # 22
        '........zcbbccbccbbccbbccddccbcebzbbaabbaabbaabbbaabbaaz........',  # 23
        '.......zbccbbccbcbbccbbccbbccbbebzbbaabbaabbaabbbaabbaabz.......',  # 24
        '......zaabbccbbabccbbaabbccbbbaezazzaazzaazzaazaazzaazzaaz......',  # 25
        '.....zabbaabbaababbaabbaabbaaaadzzzzzzaazzaazaazzaazzaazzaz.....',  # 26
        '....zcbbccbbccbccbbccddccbbccbcebzbbaabbaabbaabbbaabbaabbaaz....',  # 27
        '...zbccbbccbbccbcbbccbbccbbccbbebzbbaabbaabbaabbbaabbaabbaabz...',  # 28
        '..zccbbaabbccbbabccbbaabbccbbbaezazzaazzaazzaazaazzaazzaazzaaz..',  # 29
        '.zabbaabbaabbaababbaabbaabbaaaadzzzzzzaazzaazaazzaazzaazzaazzaz.',  # 30
        'zaddccbbccbbccbccbbccbbccddccbcebzbbaabbaabbaabbbaabbaabbaabzzaz',  # 31
    )
    v5 = (
        '.......................................zz.......................................',  # 00
        '......................................zezz......................................',  # 01
        '....................................zzadzazz....................................',  # 02
        '...................................zcbcebzbbz...................................',  # 03
        '..................................zccbbebzbbaz..................................',  # 04
        '.................................zcbbbaezazzaaz.................................',  # 05
        '...............................zzbbaaaadzzzzzaazz...............................',  # 06
        '..............................zccbbccbcebzbbaabbbz..............................',  # 07
        '.............................zbccbbccbbebzbbaabbbaz.............................',  # 08
        '............................zaabbccbbbaezazzaazaazaz............................',  # 09
        '..........................zzabbaabbaaaadzzzzzaazzaaazz..........................',  # 10
        '.........................zbccbbccbbccbcebzbbaabbbaabbaz.........................',  # 11
        '........................zbbccbbccbbccbbebzbbaabbbaabbaaz........................',  # 12
        '.......................zbccbbaabbccbbbaezazzaazaazzaazzaz.......................',  # 13
        '.....................zzaabbaabbaabbaaaadzzzzzaazzaazzaazazz.....................',  # 14
        '....................zbbccddccbbccbbccbcebzbbaabbbaabbaabbaaz....................',  # 15
        '...................zcbbccbbccbbccbbccbbebzbbaabbbaabbaabbaabz...................',  # 16
        '.................zzbbaabbccbbaabbccbbbaezazzaazaazzaazzaazzaazz.................',  # 17
        '................zbbaabbaabbaabbaabbaaaadzzzzzaazzaazzaazzaazzaaz................',  # 18
        '...............zcbbccddccbbccbbccbbccbcebzbbaabbbaabbaabbaabbaabz...............',  # 19
        '..............zbcbbccbbccbbccbbccbbccbbebzbbaabbbaabbaabbaabbaabbz..............',  # 20
        '............zzbabccbbaabbccbbaabbccbbbaezazzaazaazzaazzaazzaazzaaazz............',  # 21
        '...........zbaababbaabbaabbaabbaabbaaaadzzzzzaazzaazzaazzaazzaazzaaaz...........',  # 22
        '..........zbccbccbbccbbccddccbbccbbccbcebzbbaabbbaabbaabbaabbaabbaabbz..........',  # 23
        '.........zcbbccbcbbccbbccbbccbbccbbccbbebzbbaabbbaabbaabbaabbaabbaabbaz.........',  # 24
        '.......zzbbccbbabccbbaabbccbbaabbccbbbaezazzaazaazzaazzaazzaazzaazzaazazz.......',  # 25
        '......zbbaabbaababbaabbaabbaabbaabbaaaadzzzzzaazzaazzaazzaazzaazzaazzaaaaz......',  # 26
        '.....zbbccbbccbccbbccddccbbccbbccbbccbcebzbbaabbbaabbaabbaabbaabbaabbaabbaz.....',  # 27
        '....zccbbccbbccbcbbccbbccbbccbbccbbccbbebzbbaabbbaabbaabbaabbaabbaabbaabbaaz....',  # 28
        '..zzcbbaabbccbbabccbbaabbccbbaabbccbbbaezazzaazaazzaazzaazzaazzaazzaazzaazzazz..',  # 29
        '.zabbaabbaabbaababbaabbaabbaabbaabbaaaadzzzzzaazzaazzaazzaazzaazzaazzaazzaazaaz.',  # 30
        'zaddccbbccbbccbccbbccbbccddccbbccbbccbcebzbbaabbbaabbaabbaabbaabbaabbaabbaabzzaz',  # 31
    )
    v6 = (
        '...............................................zz...............................................',  # 00
        '.............................................zzezzz.............................................',  # 01
        '............................................zaadzaaz............................................',  # 02
        '..........................................zzcbcebzbbzz..........................................',  # 03
        '.........................................zbccbbebzbbaaz.........................................',  # 04
        '.......................................zzccbbbaezazzaaazz.......................................',  # 05
        '......................................zaabbaaaadzzzzzzaaaz......................................',  # 06
        '....................................zzbccddccbcebzbbaabbaazz....................................',  # 07
        '...................................zcbbccbbccbbebzbbaabbaabbz...................................',  # 08
        '.................................zzbbaabbccbbbaezazzaazzaazzazz.................................',  # 09
        '................................zbbaabbaabbaaaadzzzzzzaazzaazaaz................................',  # 10
        '..............................zzcbbccddccbbccbcebzbbaabbaabbaabbzz..............................',  # 11
        '.............................zbccbbccbbccbbccbbebzbbaabbaabbaabbbaz.............................',  # 12
        '...........................zzaabbccbbaabbccbbbaezazzaazzaazzaazaazazz...........................',  # 13
        '..........................zaabbaabbaabbaabbaaaadzzzzzzaazzaazaazzaaaaz..........................',  # 14
        '........................zzcccbbccbbccbbccddccbcebzbbaabbaabbaabbbaabbazz........................',  # 15
        '......................zzcbbccbbccbbccbbccbbccbbebzbbaabbaabbaabbbaabbaabzz......................',  # 16
        '.....................zabbccbbaabbccbbaabbccbbbaezazzaazzaazzaazaazzaazzaaaz.....................',  # 17
        '...................zzbbaabbaabbaabbaabbaabbaaaadzzzzzzaazzaazaazzaazzaazzaazz...................',  # 18
        '..................zccddccbbccbbccbbccddccbbccbcebzbbaabbaabbaabbbaabbaabbaabbz..................',  # 19
        '................zzbccbbccbbccbbccbbccbbccbbccbbebzbbaabbaabbaabbbaabbaabbaabbazz................',  # 20
        '...............zbccbbaabbccbbaabbccbbaabbccbbbaezazzaazzaazzaazaazzaazzaazzaazaaz...............',  # 21
        '.............zzbabbaabbaabbaabbaabbaabbaabbaaaadzzzzzzaazzaazaazzaazzaazzaazzaazazz.............',  # 22
        '............zcbccbbccbbccddccbbccbbccbbccddccbcebzbbaabbaabbaabbbaabbaabbaabbaabbaaz............',  # 23
        '..........zzbccbcbbccbbccbbccbbccbbccbbccbbccbbebzbbaabbaabbaabbbaabbaabbaabbaabbaabzz..........',  # 24
        '.........zbccbbabccbbaabbccbbaabbccbbaabbccbbbaezazzaazzaazzaazaazzaazzaazzaazzaazzaaaz.........',  # 25
        '.......zzaabbaababbaabbaabbaabbaabbaabbaabbaaaadzzzzzzaazzaazaazzaazzaazzaazzaazzaazzaazz.......',  # 26
        '......zbccbbccbccbbccddccbbccbbccbbccddccbbccbcebzbbaabbaabbaabbbaabbaabbaabbaabbaabbaabbz......',  # 27
        '....zzcbbccbbccbcbbccbbccbbccbbccbbccbbccbbccbbebzbbaabbaabbaabbbaabbaabbaabbaabbaabbaabbazz....',  # 28
        '...zcbbaabbccbbabccbbaabbccbbaabbccbbaabbccbbbaezazzaazzaazzaazaazzaazzaazzaazzaazzaazzaazaaz...',  # 29
        '.zzbbaabbaabbaababbaabbaabbaabbaabbaabbaabbaaaadzzzzzzaazzaazaazzaazzaazzaazzaazzaazzaazzaazazz.',  # 30
        'zaddccbbccbbccbccbbccbbccddccbbccbbccbbccddccbcebzbbaabbaabbaabbbaabbaabbaabbaabbaabbaabbaabzzaz',  # 31
    )
    rows = [a + b + c for a, b, c in zip(v4, v5, v6)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_gf_valley_A

# >>> cand_roof_gf_valley_B
def cand_roof_gf_valley_B():
    raise NotImplementedError('cand_roof_gf_valley_B' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_gf_valley_B

# >>> cand_roof_gf_valley_C
def cand_roof_gf_valley_C():
    raise NotImplementedError('cand_roof_gf_valley_C' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_gf_valley_C

# >>> cand_roof_lean_left_A
def cand_roof_lean_left_A():
    leg = dot.legend(
        'beodeul-noble',
        z=('roof', 0), a=('roof', 1), b=('roof', 2), c=('roof', 3), d=('roof', 4),
        A=('stucco', 0), B=('stucco', 1), C=('stucco', 2), D=('stucco', 3), E=('stucco', 4),
        v=('shutter', 1), g=('shutter', 6),
        k=('stone', 1), n=('stone', 2), p=('stone', 3), q=('stone', 4), W=('stone', 5),
    )
    # 7x1 (112x16): lb2 (2x1), hi (1x1), m (1x1), lo (1x1), lf2 (2x1)
    # lb2: 5px transparent top headroom (y=0..4), 47.5% opacity (>= 40% Q), exact 3px/row slope parallel to lf2!
    lb2 = (
        '................................',  # 00 5px transparent top headroom (y=0..4)
        '................................',  # 01
        '................................',  # 02
        '................................',  # 03
        '................................',  # 04
        '........................adccbazz',  # 05 8px apex tucked against hall
        '.....................aaabbaabzzz',  # 06 11px
        '..................adccbbccddccaa',  # 07 14px
        '...............adbccbbccbbccbbba',  # 08 17px
        '............adccbbaabbccbbaabbzz',  # 09 20px
        '.........aaabbaabbaabbaabbaabzzz',  # 10 23px
        '......adccbbccbcbccddccbbccddbaa',  # 11 26px
        '...adbccbbccbbcccbccbbccbbccbbba',  # 12 29px
        '.adccbbaabbccbbbabccbbaabbccbazz',  # 13 31px
        'zzabbaabbaabbaababbaabbaabbaazzz',  # 14 32px
        'azddccbbccddccbcbccbbccddccbbbaa',  # 15 matches lo+hi y=0 seamlessly
    )
    hi = (
        'bccbbccbbccbbbaa',  # 00 rightmost 2px flashing tuck against hall
        'abccbbaabbccbazz',  # 01
        'abbaabbaabbaazzz',  # 02
        'bccddccbbccddbaa',  # 03
        'bccbbccbbccbbbaa',  # 04
        'abccbbaabbccbazz',  # 05
        'abbaabbaabbaazzz',  # 06
        'bccbbccddccbbbaa',  # 07
        'bccbbccbbccbbbaa',  # 08
        'abccbbaabbccbazz',  # 09
        'abbaabbaabbaazzz',  # 10
        'bccddccbbccddbaa',  # 11
        'bccbbccbbccbbbaa',  # 12
        'abccbbaabbccbazz',  # 13
        'abbaabbaabbaazzz',  # 14
        'bccbbccddccbbbaa',  # 15
    )
    m = (
        'bccbbccbbccbbccb',  # 00 col 0 == col 15 -> S seam = 0.0
        'abccbbaabbccbbaa',  # 01
        'abbaabbaabbaabba',  # 02
        'bccddccbbccbbccb',  # 03
        'bccbbccbbccbbccb',  # 04
        'abccbbaabbccbbaa',  # 05
        'abbaabbaabbaabba',  # 06
        'bccbbccddccbbccb',  # 07
        'bccbbccbbccbbccb',  # 08
        'abccbbaabbccbbaa',  # 09
        'abbaabbaabbaabba',  # 10
        'bccddccbbccbbccb',  # 11
        'bccbbccbbccbbccb',  # 12
        'abccbbaabbccbbaa',  # 13
        'abbaabbaabbaabba',  # 14
        'bccbbccddccbbccb',  # 15
    )
    lo = (
        'azcbbccbbccbbccc',  # 00 outer left 2px eave overhang above L inset=2
        'zzbccbbaabbccbbb',  # 01
        'zzabbaabbaabbaab',  # 02
        'azddccbbccbbccbc',  # 03
        'azcbbccbbccbbccc',  # 04
        'zzbccbbaabbccbbb',  # 05
        'zzabbaabbaabbaab',  # 06
        'azddccbbccddccbc',  # 07
        'azcbbccbbccbbccc',  # 08
        'zzbccbbaabbccbbb',  # 09
        'zzabbaabbaabbaab',  # 10
        'azddccbbccbbccbc',  # 11
        'azcbbccbbccbbccc',  # 12
        'zzbccbbaabbccbbb',  # 13
        'zzabbaabbaabbaab',  # 14
        'azddccbbccddccbc',  # 15
    )
    # lf2: 32x16 — exact architectural mirror-twin of lean.side:lf2!
    # Cornice at y=9..15 spans x=2..31 (flush with L pilaster at x=2, 2px eave tip at x=0..1), 4px dentil rhythm!
    lf2 = (
        'azddccbbccddccbcbccbbccddccbbbaa',  # 00 32px roof (matches lo+hi y=15)
        'azcbbccbbccbbcccbccbbccbbzEWqqpA',  # 01 25px roof + raking cornice trim
        'zzbccbbaabbccbbbabccbbzEWqqAADCA',  # 02 22px roof
        'zzabbaabbaabbaababbzEWqqAADDDDCA',  # 03 19px roof
        'azddccbbccbbccbczEWqqAADDDDDDDCA',  # 04 16px roof
        'azcbbccbbccbbzEWqqAADDDDCCDDDDCA',  # 05 13px roof
        'zzbccbbaabbzEWqqAADDDDDDDDDDDDCA',  # 06 10px roof
        'zzabbaabzEWqqAADDDDCCDDDDDDCCDCA',  # 07 7px roof
        'azddzEWqqACCCCCCCCCCCCCCCCCCCCqp',  # 08 4px roof + frieze necking
        'azqEEEEEEEEEEEEEEEEEEEEEEEEEEEEq',  # 09 2px eave + 30px cornice top highlight (x=2..31)
        'zzWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW',  # 10 2px eave + 30px stone corona nose
        'zzqqqqqqqqqqqqqqqqqqqqqqqqqqqqqp',  # 11 2px eave + 30px stone fascia
        'azpppppppppppppppppppppppppppppn',  # 12 2px eave + 30px stone bed-mold lip
        'zzpnnqpnnqpnnqpnnqpnnqpnnqpnnqpn',  # 13 2px eave + 30px symmetric 4px dentils
        'zznggggggggggggggggggggggggggggn',  # 14 2px eave + 30px deep cornice shadow
        'zvggvagggggaggggaggggaggggaggggv',  # 15 soffit meets wall.storey L M y=0
    )
    rows = [lba + hia + ma + loa + lfa for lba, hia, ma, loa, lfa in zip(lb2, hi, m, lo, lf2)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_lean_left_A

# >>> cand_roof_lean_left_B
def cand_roof_lean_left_B():
    raise NotImplementedError('cand_roof_lean_left_B' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_lean_left_B

# >>> cand_roof_lean_left_C
def cand_roof_lean_left_C():
    raise NotImplementedError('cand_roof_lean_left_C' + " — 그리기 에이전트가 채운다")
# <<< cand_roof_lean_left_C


CANDIDATES = {
    'roof.gf.valley': {'A': cand_roof_gf_valley_A, 'B': cand_roof_gf_valley_B, 'C': cand_roof_gf_valley_C},
    'roof.lean.left': {'A': cand_roof_lean_left_A, 'B': cand_roof_lean_left_B, 'C': cand_roof_lean_left_C},
}
