# 버들항 건물 · 적대적 Visual QA와 사람의 허용/거절 (`beodeul-building-review`)

사용자가 새 지붕·창문·벽 질감 저작을 명시 허용한 버들항 건물 후보 경로다. 원본 도트 질감을 보존하고, 독립적인 질감·구조 Visual QA와 숨긴 반려 표본 검사를 모두 통과한 후보만 검수 화면에 공개하며, **사람이 현재 그림 해시에 대해 허용한 건물만 번들·지도에 설치한다.** (이전 반려 4종 `form-wing`/`inn`/`smithy`/`warehouse`는 기준작으로 쓰지 않는다. 기존 원본 보존 보정은 [beodeul-architecture](beodeul-architecture.md) 경로를 따른다.)

## 실행

```bash
npm run harness -- beodeul-building-review produce        # build → validate → gate → publish 직렬
npm run harness -- beodeul-building-review build|validate|gate|publish|serve --port 18317|status|export
npm run harness -- beodeul-building-review decisions export|restore|backup|status
npm run harness -- beodeul-building-review install [--profile <id>]
```

- `build`는 비공개 `staging/`에만 쓴다. 질감에서 탈락하면 구조 검사로 넘어가지 않고 차단한다. 예외 무시·수동 PASS 작성·점수 완화 금지.
- **검수 화면**: http://mdc-server:18317/ (독립 `beodeul-review.service`) 또는 슈퍼하네싱 탭 `/harness/beodeul/` · `/harness/buildings/<프로필>/`([super-harness-integration.md](super-harness-integration.md)).
  - 어두운 셸 + 잔디 무대, 대기/허용/거절/전체 탭, 회차·형태 필터(`?tab=allowed|denied`, `?round=N`, `?candidate=<id>`), 1~6배 최근접 확대, 픽셀 16px 격자, 단축키(A 허용 · D 거절 · Z 되돌리기 · `?` 도움말).
  - **`queue.py` 수정 금지 주의**: `queue.py`는 `visual_gate.files_profile()` 서명 대상이므로 수정하면 기존 영수증이 무효가 된다. `web/index.html`은 프로필 밖이며, 클라이언트에서 동시 2개 제한 + IndexedDB(`beodeul-review-images`) 캐싱 + 무대 접지 그림자(원본 픽셀·해시 불변)를 처리한다.

## 원본 도트 저작 규칙 (round 9·10 정본)

`seed.json`의 `authoring: native-parts`와 `node/native_author.py`가 원본 시트·승인된 `beodeul-architecture` 픽셀을 1:1로 조립한다(`.pixels.json`은 조립 결과 팔레트 배열). 이미지 생성·축소로 도트를 만들지 않는다.

- **형태·지붕 규칙 (round 8~)**: 지붕 덩어리는 하나(지붕 위 겹쳐 뜬 박공·버섯형 구근 금지), 곁채는 본채 지붕과 겹치지 않고 옆에 빈틈없이 붙인다, 한 건물에 벽 재질은 하나(`WALL_MATERIAL_INCONSISTENT` 방지), `HIP[112]`는 단독 지붕으로 쓰지 않는다. **기계 통과 ≠ 육안 합격**이므로 새 후보는 4배 확대로 직접 확인한다.
- **창문 파사드 규칙 (round 9, `node/author_round9.py` `wall9`)**:
  - 16×32 칸(`e` 끝 · `w` 평벽 · `b` 가새 · `v` 창 · `D` 문 · `J` 전폭 접합 기둥)을 원본 `arch:brick`/`arch:church`에서 그대로 복사한다.
  - 건물당 창문 한 종류, 목골 기둥 사이 가운데 하나, **모서리 창·문 옆 창은 `ValueError`로 코드 차단**.
  - 처마 그림자 띠는 맨 윗층만. 두 몸채가 맞닿는 면에는 바깥 2~3px 투명 여백이 있는 `e` 대신 전폭 기둥 `J`를 써서 접합부 틈(`DETACHED_WING`)을 막는다.
- **통나무집·탑 접지 규칙 (round 10, `node/author_round10.py`)**:
  - 부품을 놓을 때는 캔버스 하단이 아니라 **불투명 하단**을 바닥선에 정렬한다(탑 아래 7px 투명 여백 보정).
  - 통나무집 7종은 버들항 통나무 키트(`bd-out-cabin*`, `bd-out-log-*`)로만 조립하고 시드에 `material: "log"`를 표기한다.

## 공개 전 검증 관문 (`node/visual_gate.py` · `gate-rules.json`)

1. **파일/출처 계약**: 활성 시드 후보 전체 존재, 서로 다른 해시, 16px 정렬, 레시피↔RGBA 일치, 반려 그림 해시 금지, 입구 범위·알파·원본 crop 검사.
2. **질감 Visual QA**: 최대 5개 묶음, 새 읽기 전용 Codex 프로세스가 원본/후보/장면을 보고 `roof_grain` · `wall_grain` · `palette` · `light_consistency` 각 **94점 이상** + 결함 0. `material: "log"` 후보는 비교 기준(`ANCHORS` `reference_key`)으로 원본 통나무 오두막(`cabin-native.png`)을 사용한다(새 재질은 해당 원본 기준을 먼저 추가).
3. **구조 Visual QA**: 최대 5개 묶음, 별도 읽기 전용 프로세스가 **후보 한 채만 4배 최근접 확대**로 보고 `projection` · `roof_joints` · `single_door`(닫힌 건물 실내 입구 기준; 야외 안마당 통로 구분) · `wall_consistency` · `ground_contact` · `complete_silhouette` 각 **90점 이상** + 결함 0.
4. **숨긴 부정 대조군**: 모든 묶음에 숨긴 반려 표본(질감 반려작 / 지붕·벽 틈 / 중복 문 원본)을 섞어 모두 하한 미만 FAIL이어야 해당 묶음이 유효하다.
5. **증거 봉인·체크포인트·프로필**:
   - 각 5종 묶음 결과는 `vision-checkpoints/`에 HMAC 서명 보관한다(모델 제한 1,200초, 최대 4묶음 읽기 전용 병렬).
   - `files_profile()`은 `ROOT` 기준 상대경로를 해시하므로 체크아웃 이동으로 영수증이 깨지지 않는다.
6. **사람이 결정한 그림 면제 (`visual_gate.exempt()`, 2026-10-07 사용자 결정)**:
   - 게이트 코드·프로필이 바뀌어 옛 영수증이 무효가 되더라도, **같은 PNG 해시에 대한 사람의 최신 결정이 Allow 또는 Deny이고 자산 해시가 일치하면** 영수증 없이도 화면에 남고(`qaExemptHumanAllowed: true`), 게이트 실패가 공개를 막지 않는다.
   - 그림이 1px이라도 바뀌면 해시가 달라져 면제가 풀리며, **새 미결정 후보에는 절대 적용되지 않는다.**

## 저장 · 결정 로그 · 공용 번들 설치 · 스토어 게시

- **데이터 경로**: `~/.local/share/oprn/beodeul-building-review/`(`BEODEUL_BUILDING_REVIEW_DATA`로 QA 분리) — `review.sqlite` · `staging/` · `items/` · `visualqa/` · `gate-receipts/` · `gate-secret`(0600, 커밋 금지).
- **결정 로그**: `review.sqlite` `decisions` 테이블(append-only, PNG SHA-256 바인딩)이 정본이며 저장소 사본은 `harness-data/beodeul-building-review/decisions.json`이다(**커밋 전 `decisions export`**, `beodeul-review-backup.timer`가 매일 `~/backups/beodeul-review/`에 백업).
- **공용 번들 설치 (`install`)**:
  - `node/install.py`가 현재 그림 해시에 **허용**된 후보만 골라 `public/assets/beodeul-reviewed/chipset.png` · `src/assets/beodeulReviewedCatalog.json` · `tiledata/beodeul-reviewed/`로 굽는다(본체 3층 `bd-house-rv-*` · 바닥 그림자 2층 `bd-rv-shadow-*` · 기초 4층 `bd-rv-foundation-*`).
  - 전체 재생성: `scripts/content/rebuild-building-bundle.sh <프로필>` (`scripts/content/rebuild-beodeul-reviewed.sh`). 배선: `src/project/defaults/buildingBundle.ts`(`defineBuildingBundle`) · `beodeulReviewed.ts` · `bundled.ts` · `bundledChipsetGeometry.ts` · `defaultAssets.ts` · `beodeulCity.ts`.
  - 검증: `scripts/qa/beodeul-reviewed-store.mts <프로젝트 사본>` · 갤러리 브라우저 검증 `scripts/qa/beodeul-building-gallery-browser.mjs`(분리 포트 18319).
- **멀티 타일셋 프로필 & 스토어 올리기 (`profiles.json`)**:
  - 검수 화면·결정 로그·설치·스토어 게시는 타일셋 공통 층이다. `"gate": false` 프로필(`beodeul-props` 등)은 `node/import_candidates.py --profile <id> manifest.json`으로 후보를 넣는다.
  - 화면의 「스토어에 올리기」는 `scripts/store/publish-buildings.mts`(`OPRN_STORE_PUBLISHER`)로 plan → staging(`STORE_PUBLISH_STAGING_URL`) → production(`STORE_PUBLISH_PRODUCTION_URL`, `--confirm <contentHash>` + 일회용 `STORE_LINK_TOKEN`)을 실행한다. `harness ... publish`는 스토어 게시가 아니라 검수 화면 공개 단계다.
  - 참고문서는 분류당 64문서 한도 때문에 건물 6채씩 묶어 생성한다.
