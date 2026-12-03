# object-gate — 공용 3/4 시점 오브젝트 게이트

> 상태(2026-10-21~): **최종 판정 = Opus 5.5 medium 적대적 VQA**(사용자 결정 2026-10-21, 구 옵션 A 대체). 현재 **보정된 Opus 프로필이 아직 없어**(조건: 확실 위반 100% + 칩셋 원본 ≥90%, v5~v11 rejected) Opus 기록은 출구 효력이 없고, 출구는 서명된 사람·위임 허용(18323)과 오너 면제 규칙으로 돈다. 서명된 사람 **거절**은 Opus 통과·오너 면제를 모두 막는 최종 차단이다. 옛 Sonnet 5.5 high ×4 영수증은 조언이다.

## 왜 & 구성

지도 위에 놓이는 3/4 기물·건물·지형 조각이 정면 입면도·옆면·아이소로 번들·공용 DB·스토어에 들어오는 길을 차단한다.
- 기존 번들 시트는 소급 면제(기준선), **새 그림만** 막는다.
- 번들·공용 DB·스토어 출구는 예외 없이 막으며, 에디터 공방(사용자 프로젝트 로컬)만 사람이 직접 「그래도 넣기」를 누를 수 있다.
- 비-기물(전투 이펙트·초상·트레이너/몬스터 전투 도트·월드맵 아이콘·RM2000 캐릭터 칩)은 3/4 관문 대상이 아니며 각자 전용 하네스가 정본 관문이다.

| 파일 | 역할 |
|---|---|
| `src/harnesses/_core/objectGate/rules.ts` | 판정자 지시문, 종류(kind)별 기준, 합산(`decideObjectGate`), 프로필 |
| `src/harnesses/_core/objectGate/receipt.ts` | 그림 정규화·화소 해시, 프로필 해시, 영수증 형, 출구 판정 `objectGateRefusal` |
| `src/harnesses/_core/object_gate/__init__.py` | 굽기 스크립트용 `require_pass` · `require_all` · `pixel_sha256` (모델 호출 없음) |
| `src/harnesses/object-gate/node/final.mts` | Opus 5.5 medium 최종 판정기(`final-calibrate`·`final-review`·`final-queue`·`final-status`) |
| `src/harnesses/object-gate/node/judge.mts` | 조언/공방 판정기(`review`·`workshop`·`calibrate`·`audit`·`preview`) |
| `src/harnesses/object-gate/node/cells.ts` · `sheets.ts` · `baseline.ts` | 시트 칸 관문 · 번들 시트 목록 · `baseline-cells.txt` 생성 |
| `harness-data/object-gate/` | `final/`, `receipts/`, `waivers/`, `approvals/{hold,front_prop}/`, `style-refs/`, `baseline-cells.txt` |

### 개별 저장소 `MovieHolic-Plex/object-gate` 동기화

위 네 경로의 공유 정본은 비공개 저장소 `MovieHolic-Plex/object-gate`(로컬 기본 `~/z-project/object-gate`)이며 이 저장소에는 바이트 동일 사본(vendored)을 둔다. 서명 키(`~/.config/oprn/object-gate-hold.key`)는 어느 저장소에도 커밋하지 않는다.

```bash
npm run object-gate:sync -- status         # 0 동일, 1 차이, 2 충돌
npm run object-gate:sync -- export --push  # origin/main 기준 내보내기
npm run object-gate:sync -- import         # 원격 변경 들이기 → PR → 병합 → export
```

## Opus 최종 판정 (사용자 결정 2026-10-21)

- **판정기** `src/harnesses/object-gate/node/final.mts`: `claude -p --model claude-opus-5-5 --effort medium`(빈 임시 폴더, 도구 없음, `--setting-sources ""`). 응답 `modelUsage`가 Opus가 아니면 중단하며, 429/529는 90초 대기 후 이어 간다.
- **검사 기준(`FINAL_SYSTEM`)**: 정면 입면도(1) · 윗면 하한 미달(2) · 좌석 등판을 좌판으로 오독(2b) · 큰 부분 윗면 누락(3, 장식·좌석 등받이·팔걸이 제외) · 옆면/아이소(4) · 윗면만 있는 판(5) · 기둥 머리판 미달(6) · 종류 오기재(7, 면제 종류/`front_prop` 거짓 선언 차단) · 화풍 미달(8). 애매하면 불합격(`sure:false` → fail).
- **투표·캐시**: 한 호출 6장, 같은 화풍 종류끼리 3표 만장일치(앞 표 fail이면 뒤 표 생략). 답 캐시 `~/.cache/opus-gate/answers/<프로필>/`.
- **기록**: `harness-data/object-gate/final/<해시 앞 2자>/<화소 해시>.json`(`oprn-object-gate-final/1`), 프로필 `final-profiles/<해시>.json`. **보정된 최종 프로필**의 기록만 출구에서 효력이 있다.
- **보정 조건(`final-calibrate`)**: (a) 확실 위반 100% 차단 **그리고** (b) 알려진 정상 칩셋 원본(`calibration/originals.json`, 버들항·jp_city·v5 실내 ok·v5-large) 전체 판정 통과 ≥90%. v1~v11 반복 실험 모두 두 조건을 동시에 만족하지 못해 **현재 보정된 Opus 프로필은 없다**(v5~v11 rejected).
- **출구 우선순위**(TS `objectGateRefusal` = Python `refusal`):
  1. 서명된 사람 거절(18323) → **최종 차단**(Opus 통과·오너 면제 모두 막음).
  2. 보정된 최종 프로필의 Opus 기록이 있으면 **그 판정이 최종**(pass 통과, fail 차단 — 사람 허용·오너 면제로 뒤집지 못함).
  3. 보정된 Opus 기록이 없으면 오너 면제(해당 출구 일치 시) 또는 서명된 사람/위임 허용(`approvals/hold/`)을 적용한다.
- **대기열 일괄 판정**: `final-queue --items <json> --index <해시→PNG> --fails ~/.cache/opus-gate/fails.json --summary <요약>`. 감독·에이전트는 판정자 밖에서 기록을 손으로 쓰거나 통과시키지 않는다.

## 오너 면제 (`owner-waive`, 오너 결정 2026-11-12)

Fable 5.2 medium 한 방 그림과 그 조각의 코드 조립은 오너의 상시 결정(「구워도 되고 앞으로는 전부 오너 면제다」)으로 판정 없이 `owner-waive` 묶음에 넣어 굽는다.

- **기록**: `harness-data/object-gate/waivers/<묶음 id>.json`(`oprn-object-gate-owner-waiver/1`). 손으로 쓰지 않고 CLI 단계만 쓴다:
  ```bash
  npm run harness -- object-gate owner-waive --manifest <json> --batch <id> \
    --owner "<원문>" --decided-at <날짜> --recorded-by "<누가·위임 근거>" [--contexts bundle,shared,store]
  npm run harness -- object-gate owner-waive-extend --batch <fable-id> --contexts store \
    --owner "<원문>" --decided-at <날짜> --recorded-by "<근거>"
  npm run harness -- object-gate waivers
  ```
- **효력 규칙**:
  - 그림 화소 해시·종류가 일치해야 하며 한 화소라도 바뀌면 풀린다.
  - 기본 출구는 `bundle` · `shared` · `workshop-local`이다. **`store` 출구는 `fable-`로 시작하는 Fable 묶음에 `owner-waive` 또는 `owner-waive-extend`로 `store`를 명시한 경우에만 열린다**(2026-11-15 오너 결정; Fable 외 묶음은 스토어 확장 거부).
  - 서명된 사람 거절(18323)과 보정된 Opus 최종 판정은 면제보다 우선한다.
  - 종류 `part`는 그것이 속한 조립 그림(`partOf`)이 같은 묶음에 있을 때만 면제를 허용한다(`jp_city` 거리 계단 4건 `owner-jpstreetstairs-2026-11-15` 등; `bundle`/`shared`만 허용, 스토어 미개방).
  - **면제는 통과가 아니다.** 보고에는 반드시 «3/4 관문 미통과 — 오너 면제(<묶음 id>)» 로 적는다.
- **주요 기록 묶음**: `fable-oneshot-2026-11-12`(59장) · `fable-redraw-steampunk-city-2026-11-12`(189장, Fable 62 + 오너 승인 recolour 127) · `fable-looks-beodeul-2026-11-12`(40장) · `fable-variety-beodeul-2026-11-12`(50장) · `fable-forest-beodeul-2026-11-13`(85장) · `fable-houses-beodeul-2026-11-13`(384장) · `fable-story-steampunk-city-2026-11-13`(6장) · `fable-variety-desert-east-2026-11-13`(409장) · `fable-objects100-beodeul-2026-11-14`(105장) · `fable-objects300-beodeul-2026-11-14`(331장) 등 main의 `fable-*` 묶음은 PR #4743 이후 순차적으로 `store` 출구 확장. 검증: `python3 scripts/content/jp-city/gate_waiver_check.py` · `test/storeExitGate.test.ts`.

## 검토 대기열 · 서명 허용/거절 (`serve-holds`, 18323)

- **화면·명령**:
  ```bash
  npm run harness -- object-gate serve-holds [--port 18323] [--host 0.0.0.0]   # http://mdc-server:18323/
  npm run harness -- object-gate enqueue --batch items.jsonl --id <id> --title "<제목>" [--explain-image <png>] [--explain-text "<설명>"]
  npm run harness -- object-gate holds
  npm run harness -- object-gate selftest-holds
  ```
- **서명 기록(`approvals/hold/<해시 앞 2자>/<화소 해시>.json`)**:
  `{schema: "oprn-object-gate-hold-decision/1", pixelSha256, profileHash, kind, decision: allow|reject, decidedBy, decidedAt, by: "human"|"delegated", via, reasons, note?, delegatedBy?, evidence?, sig}`.
  `sig`는 저장소 밖 키(`~/.config/oprn/object-gate-hold.key`, `OBJECT_GATE_HOLD_KEY`) HMAC-SHA256. 세션 쿠키·CSRF·동일 Origin·저장된 `held-images/<해시>.png` 해시 재검증을 통과해야 기록된다. 손으로 쓰거나 변조한 기록은 무효다.
- **위임 허용(`by: "delegated"`)**: 감독자가 위임받아 `/api/decide`·`/api/decide-batch`로 허용을 기록할 때는 `delegatedBy`와 실제 파일 `evidence`를 모두 넘겨 `by: "delegated"`로 남긴다(사람 클릭 `by: "human"` 위장 금지; 거절에는 위임 불가). 2026-10-21 이전 소급 기록은 `note`의 「delegated by user to supervisor 2026-10-21」로 구분하며, 정정은 `redelegate-holds`, 새 그림 교체로 인한 옛 허용 철회는 `supersede-holds --sha … --by …`를 쓴다.
- **정면형 소품(`front_prop`)**: 간판·빨래/그물 건조 틀 등 한 장 정면 판은 자동 면제 시 위반이 통과하므로(`humanOnly`), `approve-front-prop --png <그림> --by <이름>`(대화형 TTY에서 사람이 화소 해시 앞 8자 직접 입력)으로 `approvals/front_prop/`에 묶어 사람 승인 경로만 연다.

## 화풍 기준 묶음 · 공방 게이트 · 칩셋 동결

- **칩셋별 화풍 기준 묶음 (`style-refs/sets/`)**: `tools/build_style_ref_sets.py`가 각 출하 번들(`jp_city`, `wizarding_world`, `atlas_biome_interior`, `joseon_baram`, `modern_city`, `beodeul_dungeon`)에서 기준 조각을 뽑는다. 후보의 `chipset`(또는 라벨 앞머리) 묶음에 해당 화풍 종류가 있으면 그 칩셋 출하본과 견주고, 없으면 버들항 묶음으로 떨어진다(`style.refSet`에 기록).
- **던전 묶음 `beodeul_dungeon` · `column` 규칙**: 동굴 기물(돌·수정은 `prop`, 나무가 아님)은 버들항 출하 던전 조각 7개를 기준으로 삼는다. 사용자 합격 부러진 기둥(`calibration/originals-user/beodeul-dungeon-broken-pillar`)은 다음 보정 개정 시 통과해야 할 표본이며, 16×32 기둥 위반은 머리판 돌출 ≥6px로 거른다.
- **공방 「한 번에 만들기」 (`workshop`)**: `bun src/harnesses/object-gate/node/judge.mts workshop --png <후보> --kind <종류> --name <이름> --label workshop/<…> [--chipset <칩셋>]` (`scripts/lib/workshopGate.mjs` 경유). PASS→넣음, REFER→`referCheck` 1회 적대 확인(`pass && sure`), FAIL→근거로 1회 재작화 후 실패 시 「못 그림」. 영수증은 `~/.cache/oprn/workshop-gate/receipts/`에 저장.
- **부품은 조립 건물로 (`kind: structure`)**: 윗면을 혼자 보일 수 없는 1층 상가 띠(`jp-sf-*`)·건물 부품은 조립 건물 그림(`_gate_assembled/manifest.json`)으로 판정받고 화소 그대로 포함될 때만 `covered by assembled`로 통과한다.
- **`jp_city` 출하 동결 (`tiledata/jp-city/gate-grandfathered.json`)**: 기존 출하본 218장은 화소 해시·종류·기존 pass 영수증이 일치하면 `grandfathered`로 통과하고, 한 화소라도 바뀌면 즉시 거절한다(종료코드 3, 덧붙이기 금지; 대조 `python3 scripts/content/jp-city/gate_grandfather.py`).
- **우회 길 제거**: `JP_GATE=skip` · `interior-plus --no-gate` · `prehistoric --dev` 관문 우회는 제거되었다.

## 시트 칸 관문 (`baseline-cells.txt` · `cells.ts`)

메타데이터 없이 시트에 붙어 들어오는 칸까지 차단한다. 시트의 비지 않은 칸은 ① `baseline-cells.txt`(스토어 출구만) ② 출구 규칙을 통과한 영수증·Opus 최종 기록의 칸 ③ 해당 출구가 열린 오너 면제 묶음의 칸 중 하나여야 한다.
- **기준선 (`npm run harness -- object-gate baseline`)**: 커밋 `86a9e1931`(main 2026-11-15, #4723)의 번들 시트 6장(버들항·조선·실내 v5·일본 도시·마법 학교·건물 검수 팩)의 비지 않은 칸에서 오너 면제 묶음 칸을 뺀 68,729 해시를 고정한다.
- **차단 색인 (`blockedCellIndex`)**: 서명된 사람 거절·보정된 Opus 불합격 그림의 칸은 기준선에 있어도 스토어 출구(`scripts/store/agentStore.mts` · `scripts/store/storeExitGate.mts`)에서 차단한다. 번들·공용 굽기 관문은 `baseline-cells.txt`를 읽지 않는다.

## CLI · Python 호출 요약

```bash
npm run harness -- object-gate final-review | final-queue | final-calibrate | final-status
npm run harness -- object-gate review --png a.png --kind tall_furniture --name "scroll shelf" --label murim/prop_scroll_shelf [--chipset <칩셋>]
npm run harness -- object-gate review --batch items.jsonl [--no-write] [--offline]
npm run harness -- object-gate check --png a.png --context bundle|shared|store|workshop-local
npm run harness -- object-gate preview --png a.png [--chipset <칩셋>]
npm run harness -- object-gate status
```

```python
import sys; sys.path.insert(0, "src/harnesses/_core")
from object_gate import require_all, ObjectGateRefused
require_all([(img, "tall_furniture", "murim/prop_scroll_shelf"), ...], context="bundle")
```
