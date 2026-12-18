---
name: ending-sequence-directing
description: Cinema-grade multi-cut ending, epilogue montage, editorial anime ED, credits roll, and post-credits stinger directing for OPRN Studio (`compose_ending` + `define_ending`). Use whenever authoring or upgrading any game's ending so the finale matches or exceeds the opening's emotional and visual craft.
---

# 엔딩 시퀀스 연출 (`ending-sequence-directing`)

오프닝이 멀티컷 에디토리얼·3D·모션 시네마인데 엔딩만 정지 배경 1장 + HTML 카드로 끝나면 작품의 여운이 반감된다.
**엔딩 역시 오프닝과 동등한 멀티컷 시네마틱 엔진(`EndingPresentation.sequence` + `afterCredits`, 도구 `compose_ending`)으로 연출한다.**

---

## 1. 엔딩 4막 리듬 구조 (Cinema ED Architecture)

1. **Act 1 · 인게임 클라이맥스 (`triggerEnding` 직전 이벤트 또는 `epilogue` 대사)**
   - 마지막 결전 승리·고백·진실 규명은 맵 위 캐릭터와 풀스크린 CG로 짧고 강렬하게 맺는다(장황한 대사 나열 금지, 2~4마디 핵심 여운).
2. **Act 2 · 멀티컷 엔딩 시퀀스 (`compose_ending` → `presentation.sequence`, 3~5컷 · 14~22초)**
   - **컷 1 (Aftermath Establishing)**: 클라이맥스 직후의 여운을 담는 핵심 CG + 느린 `cameraFocus` 줌 아웃/드리프트 + 열린 여백의 `editorialText`(CJK 자동 세로쓰기 명조 `glyph-fade`).
   - **컷 2 (Memory Montage / World Aftermath)**: 여정을 되돌아보는 회상 컷 — 이전 주요 CG·계절 풍경·`before-after` 복구 대비·또는 실제 플레이한 마을/광장을 훑는 라이브 `map-tour`.
   - **컷 3 (Wordless Breathing Cut — 무언의 호흡 컷)**: 글자 없이 음악·빛 입자·카메라 이동만 남기는 3~4초의 침묵 컷 1개를 반드시 섞어 감정을 정착시킨다.
   - **컷 4 (Finale Emblem / Title Card)**: 엔딩 제목·부제(`titleStyle: "airy-serif"`)를 열린 하늘/여백에 띄우며 마무리.
3. **Act 3 · 크레딧 롤 (`presentation.credits`)**
   - `skipEpilogueCard: true`로 설정하면 컷 4에서 중복 HTML 에필로그 카드 없이 곧장 최종 CG 위 크레딧 롤로 자연스럽게 이어진다.
   - 크레딧은 작품 제목·엔딩 번호·핵심 여운 2줄·출연 인물/제작 크레딧으로 담백하게 구성한다(에필로그 대사 전문을 그대로 복사·반복 금지).
4. **Act 4 · 포스트 크레딧 쿠키 컷 (`afterCreditsShots` → `presentation.afterCredits`, 1~2컷 · 4~6초)**
   - 트루 엔딩·히든 엔딩·후속편 떡밥에는 크레딧 종료 후 1~2컷의 쿠키 시퀀스를 붙인다(예: `"다음 가을에도, 이 옥상에서 기다릴게."` / 후속 막 복선).

---

## 2. 장르별 5대 엔딩 패러다임 (`compose_ending`)

| 패러다임 | 어울리는 장르 | 추천 컷 구성 (`shots`) | 분위기·옵션 |
|---|---|---|---|
| **A. 애니 리릭 ED · 추억 몽타주** | 연애 · 청춘 · 드라마 · 일상 | 결말 CG(`cameraFocus` + 세로 `editorialText`) → 추억 풍경 CG → 라이브 `map-tour`(교정/광장/강변) → 무언 호흡 컷 → `airy-serif` 엔딩 타이틀 + `afterCreditsShots` 쿠키 1컷 | `letterbox: 0`, `bpm: 72~78`, `tone: "warm"`, `skipEpilogueCard: true` |
| **B. 세계 복구 파노라마** | 왕도 JRPG · 판타지 · 모험 | `before-after`(폐허→회복된 왕국) → 마을/성 라이브 `map-tour` ×2 → 동료 실루엣/결말 CG → 무언 하늘 팬 → `airy-serif` 피날레 | `letterbox: 0.08`, `fx: ["dust","shaft"]`, `tone: "warm"` |
| **C. 전통·테마 기법 피날레** | 무림 · 조선 · 고딕 · 스팀펑크 · 추리 | `sumi-ink-scroll`(무림·조선) / `stained-glass`·`tarot-spread`(고딕·신화) / `train-window`·`clockwork-gears`(스팀펑크) / `evidence-board`(추리) + 결말 CG | 장르 전용 템플릿 + `grain: 0.08`, `vignette: 0.2` |
| **D. 씁쓸·느와르·비극 여운** | 호러 · 느와르 · 비극 · 배드 엔딩 | 저채도 정지 CG 느린 줌인 + 차가운 여백 타이포(`tone: "ivory"`, 1~2줄 절제) → 짧은 암전 정적 → 미해결 단서 쿠키 컷(`afterCreditsShots`) | `tone: "dark"`, `particles: "none"`, `bpm: 64`, `vignette: 0.3` |
| **E. 막 끝(Act-End) 예고편** | 1막/2막 분할 장편 RPG | 현재 막 결말 CG → 다음 막 무대 `map-tour` 암시 → `finalTitle: "제1막 끝"` + `define_ending.continueTo` 연결 | `continueTo` 버튼으로 다음 막 맵·시퀀스 직결 |

---

## 3. 실행 워크플로 (AI 조수 표준 절차)

1. **엔딩 정의 (`define_ending`)**
   - `id`, `name`, `conditions`, `priority`, `epilogue`(짧은 클라이맥스 대사 2~4줄), `presentation.backgroundResourceId`, `presentation.musicResourceId`, `presentation.credits`를 먼저 등록한다.
   - `generate_art{target:"ending", prompt, referenceResourceId}`로 엔딩 전용 키 CG를 생성해 오프닝·본편과 동일한 화풍을 유지한다.
2. **멀티컷 시퀀스 조립 (`compose_ending`)**
   - `define_ending` 직후 `compose_ending({ endingId, shots: [...], afterCreditsShots?: [...], musicResourceId, letterbox, skipEpilogueCard: true })`를 호출한다.
   - **BGM 연속성**: `define_ending.presentation.musicResourceId`와 `compose_ending.musicResourceId`를 같은 트랙으로 맞추면 런타임이 시퀀스 → 크레딧 → 쿠키 컷 → 최종 화면까지 BGM을 단 한 번도 끊거나 재시작하지 않고 자연스럽게 잇는다.
3. **도달 이벤트 연결 (`triggerEnding`)**
   - 마지막 클라이맥스 이벤트 끝에 `{ kind: "triggerEnding", endingId }`를 배치한다.
4. **멀티 엔딩 차별화**
   - 트루 엔딩·노멀 엔딩·우정 엔딩·배드 엔딩이 같은 배경·같은 컷을 재탕하지 않게 각 결말의 인물 CG·회상 맵(`map-tour`)·`editorialText`·`afterCreditsShots`를 고유하게 연출한다.
5. **연애 시뮬레이션 CG 최소 50장 기준**
   - 연애/미연시 게임에서는 오프닝·일상·공략 인물별 단계별 데이트·선물·갈등/화해·고백·멀티엔딩·포스트 크레딧 쿠키 컷 전체를 통틀어 **고유 CG 50장 이상**을 제작·배치하고 갤러리(`recordInGallery: true`)에 해금되게 설계한다(오프닝 몇 장을 본편·엔딩에서 돌려 쓰지 않는다).

---

## 4. 절대 금지 안티패턴

- **정지 1장 방치 금지**: 오프닝을 `compose_opening`/`compose_3d_opening`으로 화려하게 만들어 놓고 트루 엔딩을 정지 CG 1장 + 기본 텍스트 카드만으로 끝내지 않는다.
- **얼굴 위 글자 겹침 금지**: `editorialText.anchor`는 `cameraFocus` 시작→끝 전 구간에서 인물의 얼굴·눈을 피해 열린 하늘·여백(좌측 `x: 0.08..0.14` 또는 우측 `x: 0.86..0.93`)에 둔다. 배경이 복잡하면 `backdrop: "wash"`를 켠다.
- **중복 텍스트 반복 금지**: `epilogue` 대사를 이미 보여 줬거나 `sequence`에 엔딩 제목 컷이 들어갔다면 `skipEpilogueCard: true`를 켜서 같은 문구가 카드·크레딧에 3번 반복되지 않게 한다.
- **엔딩 BGM 뚝 끊김 금지**: 시퀀스 끝에서 별도 무음/다른 곡을 억지로 끼우지 말고 하나의 엔딩 테마곡으로 여운을 끌고 간다.
- **메타 수치 노출 금지**: 엔딩 컷·크레딧·요약에 `호감도 70`, `배려 +2`, `var_*` 같은 시스템 수치 문자열을 절대 넣지 않는다.
