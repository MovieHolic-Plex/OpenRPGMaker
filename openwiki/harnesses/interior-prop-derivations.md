# 기물 파생 — 다음 에이전트의 설계·구현 계약

2026-10-04 사용자 요청으로 만든 인수인계 정본. 실행·복구는 [운영 절차](interior-prop-derivations-operations.md),
상위 화면과 기존 공간 하네스의 경계는 [슈퍼하네싱 통합](super-harness-integration.md)을 함께 읽는다.
이 문서는 16px 실내 기물의 **서버 하네스**(18315 통합 서비스)를 다룬다. 캐릭터·몬스터·차량 하네스는 별도다.

## 1. 사용자가 결정한 제품 흐름

**자동 제안 → 사람이 체크를 더하거나 빼기 → 주문 → 후보를 사람이 고르기 → 공용 SQLite 자동 게시.**
자동 제안을 자동 주문·자동 선택으로 바꾸지 않는다. 크기는 기본 체크하지 않는다.

```mermaid
flowchart LR
  Original[기존 원본 / 선택 완료한 새 기물] --> Suggest[방향·상태·움직임 제안]
  Suggest --> Confirm[사용자가 종류·메모·크기 확인]
  Confirm --> Order[주문]
  Order --> Draw[묶음 / 크기 자식 후보 제작]
  Draw --> Check[기계 검사·독립 검수]
  Check --> Pick[사용자가 후보 확정]
  Pick --> Save[자식 그림·선택 저장]
  Save --> Bake[격리 굽기·참고문서 생성]
  Bake --> Shared[공용 SQLite 게시·재로드]
```

검수 통과는 취향의 합격 보증이 아니다. 에이전트가 사람 대신 후보를 골라서는 안 된다.

## 2. 세 계층과 현재 완료 범위

| 계층 | 구현·저장 | 실제 동작 |
|---|---|---|
| 서버 기물 제작 | Python `harness.py`·`api.py`, `picks.sqlite`·`harness.sqlite`, 체크아웃의 후보 파일 | 네 종류 파생·부분 재그림·자동 제안·공용 자동 게시 |
| 에디터 공방 | `editor/runner.ts` 등, 브라우저 IndexedDB `oprn-workshop` | 사용자 계정 모델로 기물 제작; 서버 파생/공용 게시와 별도 저장 경로 |
| 기존 공간 슈퍼하네스 | 별도 `super-harness` 실행기와 개념 DB | 통합 화면으로 연결; 기획·재료·지도·조수 검수는 자체 gate |

`/harness`는 통합 입구, `/harness/props`는 기물 단독 화면이다. 기물 확정 → 공용 게시까지 구현됐으며, 공간 실행기의 survey 자동 수신·설치는 별도 통합 단계다. 공용 게시도 앱 번들 릴리스나 git 머지를 대신하지 않는다.

## 3. 수정할 때 찾을 파일

| 변경 목적 | 먼저 읽을 파일·함수 |
|---|---|
| 추천 조건·가족 중복 제거 | `src/harnesses/interior-props/derive.py`: `suggest`, `suggestions`, `_use`, `_stem` |
| 방향·상태·모션의 정의 | 같은 파일: `make_set`, `_facing_slots`, `_layout`, `_seed` |
| 크기 자식 | 같은 파일: `make_size`; `scripts/content/hand-interior-pick/common.py`: `resize_spec` |
| 파생 작업지시서·검수 | `derive.brief_lines`, `derive.review_text`, `brief.make`, `harness._top_gate` |
| 원본/다른 칸 화소 고정 | `derive.lock_check`; `harness.py` 후보 검사 경로 |
| 확정 후 자식 저장 | `api.decide`, `derive.slice_pick`, `_write_pick_image`, `picks_db.apply` |
| API 주문·부분 재그림 | `api.derive_order`, `api.draw`; `harness.draw` |
| 사용자 화면 | `web/index.html`: `renderSuggestions`, `renderPick`, `updateSelection`, `redrawSize` |
| 모션 재로드·신규 등록 | `install_picks._loop_frames`, `_plan`, `variant_meta`; `new_items.register` |
| 시트·속도·중복 제거 | `scripts/content/hand-interior/build_tileset.py`: `Sheet.add`, `item_frames` |
| 공용 게시·번호 보존 | `shared_publish.py`; `publish_shared.mjs`; `scripts/lib/sharedContentSqlite.ts` |
| 공용 킷 배치·분류 | `src/editor/panels/spatialCatalog.ts`; `list_spatial_designs`·`stamp_object` |
| 통합 화면·자료 전달 | `web/super.html`, `super_bridge.py` |

## 4. 정본 데이터와 파일 관계

| 자료 | 소유·용도 | 삭제/이동 시 영향 |
|---|---|---|
| `$HIP_DB` 또는 `$HIP_DATA/picks.sqlite` | 실제 사용자 선택, 이벤트·현재 상태 | 선택 정본 손실 |
| `$PROP_HARNESS_DATA/harness.sqlite` | 판·일꾼·검수·사용자 피드백 | 진행·판 번호·피드백 손실 |
| `tiledata/hand-interior/new/{items,sets}.json` | 새 원본·파생 자식 정의 및 하네스 묶음 좌표 | 기물·묶음 분할 복원 불가 |
| `tiledata/hand-interior/pick/candidates/<slug>/` | 후보 pxgrid·팔레트·PNG·모션 띠·크기 명세 | 굽기 실패/누락 |
| `tiledata/hand-interior/pick/picks.json` | SQLite에서 내보낸 굽기 입력 | 다음 export가 DB 상태로 덮음 |
| `$PROP_HARNESS_DATA/rounds/h<N>/` | 판별 작업지시서·기준·검수 자료·부분 재그림 `lock.json` | 제작 근거·lock 손실 |
| `$PROP_HARNESS_DATA/shared-publish.sqlite` · `baselines/<rev>/` | 게시 대기열 · 이전 게시판 사양/시트/예제 칸 | 번호 고정 불가 |
| 호스트 `shared-content.sqlite` | 다른 프로젝트가 쓰는 공용 라이브러리 | 해당 호스트 공용 팩 손실 |
| `derived.sqlite` | 상태 gzip·테두리 차이 캐시 | 재생성 가능(정본 아님) |

`PROP_HARNESS_DATA`만 바꿔도 후보·items·sets와 선택 DB는 기존 대상을 쓸 수 있으므로 환경 변수와 콘텐츠 루트를 분리해 확인한다.

## 5. ID·원본·묶음·자식의 계약

| 종류 | 묶음 ID | 설치할 자식 ID | 설치 형태 |
|---|---|---|---|
| `facing` | `chair S #facing` | 크기 일치 기존 `chair E/N/W`, 없으면 `<원본> ~E/N/W` | 방향별 별도 기물 |
| `state` | `royal chest #state-open` | `royal chest ~open` | 상대 상태 별도 기물 |
| `loop` | `lava brazier #loop` | `lava brazier ~motion` | 한 기물에 반복 애니메이션 |
| `size` | 묶음 없음 | `armchair ~2x2` | 다른 크기의 별도 기물 |

- 묶음은 **제작·검수용**이며 게임 기물이나 공간 킷으로 굽지 않는다. 원본 칸은 고정 참고 칸이다.
- ID는 영문 접미사를 쓰며 새 ID와 `slug()` **둘 다** 중복을 확인한다(기본 상태 접미사: `open`/`closed`/`on`/`off`/`sat`/`lying`/`broken`/`empty`/`full`, 기타는 `alt<N>`).
- 자식 정의·메타에 `parent`/`derive`/`slot`(모션은 `setId`, `animation:{frames,ms}`)을 남기고 `handInteriorSpec.json`의 `derivationSets`에 기록한다.

## 6. 자동 제안 규칙 (`GET /api/harness/suggestions`)

읽기 전용이며 모델 호출·주문·선택을 만들지 않는다.
- 대상: 기존 원본 및 non-v5 선택 새 원본(묶음·`parent` 자식 제외).
- 방향: `kind=floor` + sit/sleep 또는 방향 짝 존재(wall/hang/flat 제외). 방향 가족은 S/E/N/W 첫 원본만 제안.
- 상태: open/switch 또는 꺼진 불빛(`flat` 가능, `states.others` 상대 상태 우선).
- 모션: 켜진 light + 현재 atlas 프레임 1. 크기는 창에서 수동 추가(1~8칸).
- 이미 주문한 종류는 기본 체크에서 빼고 상태(`drawing`/`ready`/`done`/`failed`/`ordered`)를 표시한다.

## 7. 묶음 형식·방향 기하·부분 재그림·검수

- **`sets.json`**: `slots`의 `x/y/w/h`는 **화소**, `foot`은 **16px 타일 칸 수**다.
- **방향 기하**: 솟음 `max(0, H - fh*16)`, 90도 축 방향은 `W=fh*16, H=fw*16+솟음, footprint=[fh,fw]`. 바닥 정렬로 가로 배치하며 전체 캔버스는 16배수. 카메라 남쪽 위·빛 왼쪽 위 고정(동/서 단순 좌우 반전 금지).
- **부분 재그림 (`POST /api/harness/draw`)**: `{ids:[묶음ID], base:"h<N>-A", slot:"E"}`. `lock.json`으로 대상 외 칸의 RGBA 고정을 검사한다(`derive.lock_check`). 모든 슬롯이 `locked:false`인 신규 제작 묶음은 `seed.png` 없이 명세 `canvas`·빈 슬롯만 검사한다.
- **검수 수치 계약**: 묶음의 고정 원본 칸은 판정 제외, 시점·윗면 두께는 원본 칸과 비교한다(`review.md` TOPRULE과 품목별 `topMin` 기준 — 작은 탁상 소품에 가구 3행 전역 하한 적용 금지).
- **크기 파생 vs 기존 크기 변경**: `make_size`는 원본을 보존하는 별도 자식(`<원본> ~WxH`), 화면의 `크기 바꿔 다시 뽑기`(크게 ×1.5 올림 · 작게 ×2/3 내림 · 직접 1~8칸)는 같은 기물의 `resize.json`을 바꾸고 `base:''` + 메모 맨 앞 `WxH칸`으로 재주문한다.

## 8. 확정·자식 저장·모션 패킹

- `api.decide`: 오래된/중복 확정 409. 묶음 확정 시 `derive.slice_pick`이 자식 파일(`.png`/`.pxg`/`.pal`)과 선택 DB(`picks_db.apply`)를 먼저 저장하고 부모 묶음 선택을 기록한다(단일 분산 트랜잭션이 아니므로 중간 실패 시 상태 대조).
- **모션 규격**: 기본 **4프레임 · 150ms**(주기 600ms, f0 = 고정 원본). `<후보>.loop.png` + `<후보>.loop.json`(`{version:1, frames, ms, width, height, sha256}` — **`sha256`은 Pillow RGBA `strip.tobytes()` 해시**, PNG 파일 바이트 아님).
- `install_picks._loop_frames`가 해시·크기·첫 프레임 일치를 검증하고, `build_tileset.py`가 `animationStrips` `fps = 1000/ms`로 굽는다(모든 프레임이 같은 칸은 정지 칸으로 합침; 움직이는 칸은 화소·통행·fps가 모두 같을 때만 중복 제거). 손상된 띠를 정지 그림으로 대체하지 않는다.

## 9. 공용 등록 (`shared_publish.py`)과 화면 조작 계약

- **공용 게시**: 확정 후 `queue_shared_publish`가 3초 디바운스로 합쳐 `/tmp/oprn-prop-publish-*` 격리 스냅샷에서 `baselines/<rev>/`으로 기존 칸 번호를 고정한 뒤 `build_tileset.py` → `prepare-references.mts` → `publish_shared.mjs` 순서로 `shared-content.sqlite` 라이브러리 `oprn-hand-interior-harness`(타일셋 `shared_hand_interior_harness`, `projectDefaults:true`)에 CAS 게시·재로드 검증한다.
- **배치 바인딩**: `list_spatial_designs({kind:"object", query})` → `stamp_object(objectId: "kit:shared_hand_interior_harness/shared_hand-interior:<기물 ID>")`. 고정 번들 `build_hand_interior_room` 번호와 섞지 않는다.
- **화면 계약 (`/harness#props`, 이름·그림 우선)**:
  - 카드 1회 클릭은 임시 선택(`updateSelection`으로 DOM 교체 없이 클래스/ARIA만 갱신해 `dblclick` 단절 방지), **그림 더블클릭** 또는 Enter/확정 버튼으로 확정·다음 이동(5초 지연 전송/되돌리기, `pagehide` 시 `sendBeacon`).
  - `/harness#materials` 공용 탭은 `publication.state=done && receipt.revision == shared.revision`일 때만 반영 완료로 표시한다.

## 10. 알려진 한계 및 이어받는 기준

1. 파일·다중 DB 간 원자적 복구 저널 없음 / 프로세스 밖 JSON 쓰기 잠금 없음(동시 서버·스크립트 저작 금지).
2. 같은 묶음 재주문 시 `sets.json`·`seed.png` 덮어쓰기 및 기존 자식 정의 미갱신 주의.
3. 다중 주문의 사전 일괄 검증 미비(HTTP 400 뒤 앞선 정의 변경 여부 확인).
4. 픽셀 의미(몸통 고정·광원·북쪽 방향)는 기계 검사로 완전 증명 불가 → 사람 선택 필수.
5. 호스트 공용 게시와 앱 번들 릴리스·공간 하네스 자동 수신은 별개다.

완료 보고는 코드 커밋 · 후보 제작 · 사용자 선택 · 자식 재로드 · 시트 패킹 · 공용 행 재로드 · 프로젝트 로드 · 게임 재생 층을 구분해 적으며, 검증 목적으로 유료 주문이나 사람 대신 선택을 하지 않는다.
