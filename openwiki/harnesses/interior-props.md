# interior-props — 손 도트 실내 기물 (16px)

서버 통합 화면의 이름은 **슈퍼하네싱**. `/harness`는 기물·파생과 기존 공간·개념/재료 주문서,
공용 재료를 연결한다. 기물 단독 화면은 `/harness/props`.
범위·다른 워크트리와의 재료 전달 계약은 [통합 문서](super-harness-integration.md).
기물 파생을 이어받는 에이전트는 [설계·구현 계약](interior-prop-derivations.md) →
[실행·복구·이관](interior-prop-derivations-operations.md)을 먼저 읽는다.

## 에디터 공방 (아래 서버 하네스와 저장 경로가 다름)

- 매니페스트: `src/harnesses/interior-props/harness.ts`. 들어오는 길: 에디터 「공방」(왼쪽 막대). CLI·조수 도구 없음.
- 이 서버의 작업자용 파이썬 하네스는 같은 폴더의 `harness.py`·`web/`(README.md). 에디터 실행기는 `editor/`.
- 흐름: 후보 5장(방향 A~E) → 깨짐 검사(크기·투명 배경·위 패딩·접지선) → 고치기 ≤2 → 자기 점검 1 → 독립 검수(vision) → 꼭대기 면 판정(가구 윗면 3행 미만 = FRONT) → 다시 그리기(시도 ≤3) → 사람이 고른다.
- 팔레트: `editor/v5Palette.json`(v5.pal 램프 29개에서 생성) + 그림자 2색 + 지금 그림에만 있는 색(own:N).
- 기준 그림: 이 프로젝트에서 고른 같은 분류 후보 → 닮은 기물(refs) → 같은 분류 원본(`editor/viewFail.json` 의 3/4 위반 원본·벽면 걸이·바닥 무늬 제외).
- 예시: `public/assets/harnesses/interior-props/examples/`(합격/불합격 표본, 원본은 `examples/`).
- 저장: 이 기기 IndexedDB `oprn-workshop`. 칩셋에 굽기 및 에디터 공방 구조·데이터 재생성은 [editor-workshop.md](../editor-workshop.md)를 따른다.

## 서버 하네스의 파생 (2026-10-04)

`derive.py`·`api.py`·`web/index.html`은 기존 후보를 원본으로 방향·상태·움직임 묶음과 크기 자식을 만든다.
후보는 사람이 고른다. 자세한 사용법은 같은 폴더의 `README.md` 「파생」 절.

움직임 묶음을 고르면 `<원본> ~motion` 자식을 등록하고 첫 프레임 PNG/pxgrid와 전체 `.loop.png`·`.loop.json`을 함께 저장한다.
`picks.sqlite` 선택을 내보내고 다시 읽어 `install_picks.py` → `new_items.register` → `build_tileset.py`로 굽는다.
모션은 4프레임·150ms이며 `animationStrips.fps=1000/150`을 그대로 쓴다. 기존 12프레임·10fps 규칙으로 바꾸지 않는다.
칸 중 모든 프레임이 같은 곳은 정지 칸으로 합친다. 움직이는 칸의 중복 판정은 프레임 화소·통행·속도를 함께 비교한다.
저장된 띠의 크기·화소 해시·첫 프레임·명세가 맞지 않으면 굽기 보고서에 이유를 남기고 그 자식을 건너뛴다.
`handInteriorSpec.json`에 자식의 `parent/derive/setId/slot/animation`과 고른 묶음의 `derivationSets`를 싣는다.
방향 파생에서 이미 존재하던 의자 동·북·서에도 이 관계를 남긴다. 원본 자리를 다른 기물로 바꾸지 않는다.
자식 저장에 실패하면 API는 부모 판을 확정 기록하지 않아 같은 요청으로 다시 시도할 수 있다.

## 서버 확정 → 공용 SQLite 자동 등록 (2026-10-04)

화면 `/harness`에서 후보를 확정하면 `picks.sqlite` 커밋·파생 자식 저장 뒤
`shared_publish.py`의 내구성 있는 대기열에 넣는다. 옛 `/api/pick`의 선택/변형 변경과
`/api/revert`도 같은 길로 보낸다. 서버 시작 때 현재 선택을 대조하여 누락을 소급 반영한다.
에디터 공방의 IndexedDB 저장은 별도 경로이며 이 자동 등록의 대상이 아니다.

- 대기열/로그: `$PROP_HARNESS_DATA/shared-publish.sqlite`, `shared-publish.log` (기본 `~/.local/share/oprn/prop-harness`).
- 3초 동안 들어온 확정을 합쳐 최신 선택판을 격리 폴더에서 굽는다. 후보를 대신 고르지 않는다.
- `build_tileset.py` → 예제 맵 픽셀/통행 검사 → `prepare-references.mts` → `publish_shared.mjs`.
  선택된 단품/파생 자식/함께 쓰기 변형 누락은 실패다. 묶음 자체는 제외한다. 그림·지침·참고 이미지를 함께 등록한다.
- 저장 대상: `$OPRN_SHARED_CONTENT_SQLITE` 또는 `$XDG_DATA_HOME/oprn/shared-content.sqlite`.
  라이브러리 `oprn-hand-interior-harness`, 타일셋 `shared_hand_interior_harness`.
  `projectDefaults:true`라 같은 호스트의 새/기존 프로젝트가 공용 목록을 로드할 때 자동 설치한다.
  이미 열린 편집기는 다시 열어 최신 공용 목록을 읽는다.
- 이전 공용 판본의 사양/시트/예제 칸을 데이터 폴더의 `baselines/<revision>/`에 **게시 전에** 보존한다.
  다음 굽기는 공용 DB의 실제 판본에 해당하는 자료로 번호를 고정한다. 새 칸은 뒤에 붙인다.
  필요한 이전 자료가 없으면 게시를 중단한다(번호를 임의로 재배치하지 않는다).
- 라이브러리 CAS 트랜잭션 저장 뒤 같은 행을 다시 열어 해시를 확인한다.
  전체 수 GB DB를 재로드하지 않는다. 성공 전에는 이전 공용판이 유지된다.
- 화면에 대기/반영 중/완료/실패를 표시한다. 실패는 선택을 취소하지 않으며 60초 뒤 자동 재시도한다.
  실패 화면의 「지금 다시 시도」는 `POST /api/harness/publish`로 강제 재등록한다.
  서버가 30초마다 미완료 작업을 확인해 꺼진 일꾼을 다시 띄운다. 서버 재시작 후에도 대기열을 다시 읽는다. 빌드 도중 들어온 확정은 다음 게시판에 반영한다.
- 공용 팩의 기물은 `list_spatial_designs(kind:object)` → `stamp_object(kit:shared_hand_interior_harness/...)`로 쓴다.
  기존 번들의 `build_hand_interior_room` 고정 사양과 번호를 혼용하지 않는다.
  자료집 공용 분류도 설치된 공용 타일셋의 실제 킷 신원을 확인한다.

수동 재등록: `python3 src/harnesses/interior-props/shared_publish.py --force`.
이 경로는 호스트 DB 게시이며 git 커밋/PR이나 앱 번들 릴리스는 자동으로 하지 않는다.


## 자동 파생 제안 화면 (2026-10-04)

이전 Claude 세션에서 사용자가 고른 C안: 하네스가 쓰임새로 먼저 제안하고,
사용자가 체크를 더하거나 빼서 주문한다. 자동 생성 주문은 이 안에 포함되지 않는다.
기존에는 파생 창 안의 기본 체크만 있었다. 이제 서버 화면의 「자동 제안」 탭과
기물 후보 화면의 「자동 제안」 줄에서 창을 열기 전에 추천을 볼 수 있다.

- `GET /api/harness/suggestions` → `derive.suggestions()`.
  기존 원본과 원본 선택을 마친 새 기물을 읽는다. 묶음·파생 자식은 재추천하지 않는다.
- 앉기/눕기·방향 짝 → 방향 4, 열기/장치 → 다른 상태, 불빛 → 반복 움직임.
  이미 꺼진 불빛은 켬 상태를 제안한다. 이미 움직이는 기물은 모션을 기본 체크하지 않는다.
  상태 메타의 상대 상태를 우선한다(열린 상자 → 닫힘, 압력판 → 눌림).
  flat 장치도 상태 파생이 가능하다. 크기는 사용자가 창에서 더하며 기본 체크하지 않는다.
- 방향 가족과 상태 가족은 한 원본만 목록에 표시한다. 기존 파생 주문은
  그리는 중/고를 차례/선택 완료/생성 실패로 구분한다. 목록은 미주문 제안을 먼저 보여준다.
- 「이미 주문한 파생 포함」으로 기존 주문도 볼 수 있다. 이름·분류 검색과 방향/상태/움직임 필터.
  미주문 제안에서 창을 열면 이미 주문한 종류는 기본 체크에서 뺀다. 다시 체크하면 새 판을 주문할 수 있다.
- 목록·미리보기는 읽기만 한다. 모델 호출과 대기열 추가는 창의 「주문」을 누를 때 시작한다.
  실제 후보 선택은 여전히 사용자가 한다. 공용 DB 자동 등록은 그 후보를 확정한 뒤에 이어진다.

### 공간 감독의 공급자 오류 복구 (2026-10-05)

실제 모델 로그의 429/일시 장애/문맥 thrashing은 품질 FAIL과 구분하여 기술 실패로 반환한다.
Super-harness는 후보별 원래 draw/review/review2 단계와 attempt, 그림을 보존하고 지속 예약으로
재개한다. 공급자 오류를 이전 PNG의 품질 불합격으로 잘못 처리하여 다시 그리지 않는다.

### 부착 소품의 실제 받침 대기 (2026-10-06)

격리 제작 seed의 `reviewDependencies`는 품목별 `[{"item":"받침 id","candidate":"h8-A"}]`를 받는다.
그림 제작은 병렬이며 소품 검수만 지정 받침의 기계·독립 검수 PASS까지 기다린다.
미지정 후보를 대신 선택하지 않는다. 실제 PNG가 투명하면 기술 오류로 멈추고 그림 시도를 소비하지 않는다.
검수 pack의 `native-hosts.json`에 실제 PNG 경로·해시를 보존하고 검수 프롬프트에도 제공한다.
이전 `v5.png` 빈 자리나 옛 맥락 이미지로 실제 접촉을 반려·승인하지 않는다.
누락·실패·순환 의존성은 원본을 보존한 기술 실패로 보고한다. 생성 준비자는 이 seed와 코드도 배치 승인 자료에 묶는다.

## 마을 기물 300종 배치 (`town_batch.py`)

현대 90 · 중세 RPG 90 · 시간여행 판타지 60 · 증기마도 판타지 60, 총 300종 고유 마을 기물의 정본 목록은
`harness-data/interior-props/town-300.txt`, 실행기는 `src/harnesses/interior-props/town_batch.py`다.

```bash
python3 src/harnesses/interior-props/town_batch.py validate|register|queue|status|watch
```

- `validate`는 90/90/60/60 수량·기존 목록 충돌·크기/윗면/대형 blockout/참고 id를 검사한다.
- `register`는 `new/items.json`을 백업 후 원자 추가하고, `queue`는 종류별 후보 2개(총 600후보/300판)를 시대 교차 순서로 대기열에 넣는다(429 전송 실패는 `watch`가 지수 백오프로 최대 5회 재시도, 품질 FAIL 덮어쓰기 금지).
- **공용 DB·조수 연동**: 인간 선택 확정 전에는 공용 배포하지 않으며, 확정된 킷만 `shared-content.sqlite`의 `oprn-hand-interior-harness`(`shared_hand_interior_harness`, `projectDefaults:true`)에 `사용자 선택`·`슈퍼하네싱` 태그로 자동 게시된다. `list_spatial_designs`는 동일 적합도에서 사용자 선택 기물을 우선 반환하며, 실내 골조(`build_hand_interior_room`) 뒤 `stamp_object`로 배치한다.
