---
name: rpg-prestige-and-playtest
description: Use when elevating a playable OPRN RPG to Final Fantasy / Octopath prestige quality or running an adversarial QA & visual QA polish loop — unified gilded/classic UI Look, HD-2D 4-layer atmosphere, canon DB/menu/icon/charset hygiene, climax choices & exploration density, ending/credits craft, and full start-to-ending + backtrack verification. JRPG 최종 품격 폴리싱(FF/옥토패스급 UI·HD-2D·메뉴/DB·선택지·엔딩)과 적대적 QA·VQA 마감 루프에 쓴다.
---

# RPG 최종 품격 폴리싱과 적대적 QA·VQA (rpg-prestige-and-playtest)

기능이 돌아가는 초안 RPG 를 **파이널 판타지·옥토패스 트래블러 수준의 마감**으로 끌어올리고, 실제 플레이와 육안 VQA 로 빈틈을 0 으로 잠그는 실전 절차다(`read_assistant_skill({id:"rpg-prestige-and-playtest"})`).

## 1. 첫 판부터 켜야 하는 UI·HD-2D 4층 품격 패키지

기본 회색 대화창·`postFx: "none"`·빈 광원 상태로 남겨 두면 맵 구성이 좋아도 프로토타입처럼 보인다. 작품 톤에 맞춰 아래 4층을 한 묶음으로 세팅한다.

| 층 | 핵심 설정 | 확인 기준 |
|---|---|---|
| **① UI Look 통일** | `uiLook: "gilded"`, `dialogueStyle: "gold"`, `menuUiStyle: "party-first-warm"`, `logoStyle: "gold"`, `menuStyle: "plain"`(또는 키아트 가독성용 `"window"`), 충돌 `meta.oprnVnLook` 해제 | 타이틀·대사창·메뉴·세이브·엔딩 카드가 같은 금속·크림 톤으로 통일 |
| **② 타이틀·배너** | 타이틀 5중 이펙트(별빛·안개·꽃잎·금빛 광휘 등 절제된 조합) + 지역 진입 `"classic"` 정통 장식선 `locationBanner`(실내 입장은 `wait: false`) | 첫 화면 3초 안에 상업 RPG 인상, 실내 진입 배너가 조작을 막지 않음 |
| **③ HD-2D 후처리·조명** | 모든 스토리 맵에 `postFx`(낮·황혼·별밤·모노크롬 필름) + 야외 `cloudShadows` + 가로등·창문·화로·촛불 동적 점광원 + `atmosphereEffects` | 맵마다 고유한 시간대·색온도·입체감, `postFx: "none"` 방치 맵 0 |
| **④ 컷신·회상 격차** | 현재(컬러·따뜻한 광원) ↔ 회상(28칸 최소 폭·공허 `48512`·`grayscale: 100`·35mm 그레인) ↔ 절정(붉은 노을·유성우 스웰) | 1장 캡처만 봐도 현재·과거·절정이 즉시 구분 |

## 2. 메뉴·DB·아이콘·배역 칩 공장 기본값 전면 제거

플레이어가 메뉴(`Esc`)를 여는 순간 작품 몰입이 깨지지 않게 아래 항목을 끝까지 채운다.

1. **직업·스탯·스킬·초기 장비**: 공장 기본 `10G`·전원 「전사」·동일 HP/MP·빈 장비 칸을 지우고, 파티원마다 작품 설정에 맞는 직업명(`마법사`·`용사`·`성직자`·`전사`)·성장 스탯·시그니처 스킬·초기 장비·현실적 소지금을 부여한다.
2. **검증된 고유 아이콘**: 모든 소모품·마도서·장비에 동일한 기본 열쇠 아이콘을 돌려쓰지 말고, 품목 성격이 읽히는 검증 아이콘으로 분화한다.
3. **1줄 UI 명칭(말줄임 `…` 0)**: 상태창·세이브 슬롯의 직업명·맵명, 하단 상호작용 알약(`Z 조사 · <이름>`)에 노출되는 `event.name`(2~10자 한국어, 개발 메모 금지), 좌측 크레딧 영문 부제(24자 이내)를 모두 1줄로 끊어 잘림을 없앤다.
4. **배역 걷기 칩 색 일치**: 직업 복장(예: 성직자 흰 로브 vs 전사 튜닉)이 걷기 칩과 어긋나면 픽셀 단위로 톤을 보정해 초상화·메뉴·필드가 같은 인물로 읽히게 한다.

## 3. 상호작용 밀도·절정 선택지·실제 자원 피드백

1. **절정 선택지와 실제 연출 변화**: 이야기 절정(유성우·결심·작별)에는 3지선다 선택지를 넣어 대사·감정 반응이 분기되게 하고, 시그니처 마법·상점 구매에는 대사만 띄우지 말고 `changeGold`·`changeItem`·`setWeather`·`m2-047-flash-screen`·`toastNotification`(`subtitle` 필드 — `toast`/`body` 금지)으로 수치와 화면을 실제로 바꾼다.
2. **조용한 실내 4~6점 조사 밀도**: 서점·여관·서재처럼 전투가 없는 이야기 실내는 실제 가구(벽시계·책장·상자·약장·진열대 등) 4~6점에 인물 성격을 담은 조사 대사를 붙인다.
3. **상점 카운터 & 2칸 높이 기물 정렬**: 점원은 카운터 뒤(`y-2`), 대화 트리거는 카운터 앞면 3칸(`x-1..x+1, y` — 플레이어 발판 `y+1` 투명벽 금지). 독서대·벽시계 등 2칸 높이 기물은 `upperTiles !== -1` 하단 충돌 칸에 정확히 붙이고 실화면으로 가로 1칸 어긋남을 확인한다.
4. **초상화 위생**: 영웅에서 초상 없는 NPC·나레이션으로 전환하거나 대화 종료 시 `changeFace({resourceId:""})` 로 명시 해제한다(`undefined` 금지). 맵 우측 끝(`x >= width - 5`) 기물 조사 시 흉상은 `position: "left"` 로 띄워 우측 캐릭터·기물 겹침을 피한다.

## 4. 적대적 플레이테스트 & 육안 VQA 마감 루프

기계 통과(PASS)만으로 끝내지 않고, 아래 6가지를 실제 실행 + 스크린샷 육안 검수로 잠근다.

1. **전 구간 + 역주행(Backtrack)**: 새 게임 → 오프닝 → 전 맵 주요 컷신·선택지 → 엔딩 → 크레딧 → 타이틀 복귀를 완주하고, **Map N → Map N-1 역주행** 시 완료 스위치(`sw_*_done`)가 자동 컷신 재실행을 막고 남은 NPC 초상·후일담을 유지하는지 확인한다.
2. **트리거·경계 파괴 테스트**:
   - 넓은 3칸 통로 좌·우 끝 칸으로 진입해도 `moveEvent` 미발동 없이 본편이 실행되는지
   - 다리 난간(`y-1`·`y+2`) 차단 및 도로 끝 서사 가드가 이탈을 막는지
   - 이별·알현 컷신에서 `changeParty(remove)` 가 첫머리에 실행돼 팔로워↔NPC 도플갱어가 없는지
3. **선택지 위젯 감지**: 자동 플레이 스크립트는 활성 `choices` 메뉴가 일반 대사 진행 표시(`▼`/`■`)를 숨긴다는 점을 고려해 선택지 위젯을 명시 감지·입력한다.
4. **엔딩·크레딧 마감**: `fadeOut` 직후 `triggerEnding` 암전 금지(`scene-ending-under-fade` 0), 이벤트 에필로그 직접 연출 시 `endings[].epilogue: []`(`scene-ending-duplicate-epilogue` 0), 크레딧 1줄 줄바꿈·타이틀 복귀 정상화 확인.
5. **육안 스크린샷 검수**: 오프닝 세로 캡션 얼굴·투구·스킵 겹침, 1칸 기물 어긋남, 대사창 2줄 안전 폭(50~65자), 우측 끝 초상화 겹침, 콘솔·페이지·네트워크·텍스처 오류 `0`건을 실화면으로 확인한다.
6. **정본 저장·재로드**: `project.switches` 배열 무결성(`.push({id, name})`) + 이벤트 최상위 `trigger`/`commands` 와 `pages[0]` 동기화 + SQLite 재로드(`loadSnapshot`) + `lintScenePolish === 0` 으로 최종 확정한다.
