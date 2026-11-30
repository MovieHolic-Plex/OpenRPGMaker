# 공용 몬스터 시트 정본과 옛 그림 폐기 (2026-11-26 갱신)

> **현행 상태 (`#5277`, 2026-11-26):** 구형 3×3 번들 106종(PNG 212파일)과 중복 base64 모듈을 모두 삭제하고,
> **`public/assets/generated/pixel-enemies/` 48종 5×4(20칸) 시트**와 대응 초상(`public/assets/generated/pixel-enemy-portraits/`)을 정식 번들(`PIXEL_ENEMY_SHEETS`)로 운영한다.

## 공용 시트 계약 (`src/assets/pixelEnemySheets.ts`)

- **정식 번들 48종 (`PIXEL_ENEMY_SHEETS`):** 모두 `grid: "5x4"`(5열×4행 = 20칸), 셀 정사각 48/64/96/128/192px, 1:1 도트, 알파 0/255, 오른쪽(아군 쪽) 바라보기, 도트 측면 전투(`retro2003`) 2배 표시.
  - 0~8 기본 포즈: `idle_a/b/c` · `windup` · `move` · `attack` · `recover` · `hit` · `dead`.
  - 9~19 확장 포즈: `attack_mid` · `cast_charge` · `cast_release` · `guard` · `weak`(HP ≤ 25%) · `intro` · `move_b` · `hit_b` · `attack_b` · `stunned` · `enrage`(HP ≤ 50%).
  - 격자 규격·확장 칸 매핑은 `src/assets/pixelEnemyGrid.ts`가 소유하고, 접촉 경계는 `battleContactBounds.json`이 5×4 기준으로 관리한다.
- **초상 파생 (`src/assets/pixelEnemyPortraits.ts`):** 자료집·미리보기·필드 몬스터 등 일반 이미지 소비자는 `idle_a` 한 칸 초상을 받는다(시트 전체를 `<img>`로 보내지 않는다). `collectWebExportAssets`는 같은 ID의 초상과 포즈 시트를 함께 싣는다.
- **사용자 업로드·프로젝트 공방 우선권:** 사용자 업로드가 공용 ID를 재사용하거나 프로젝트 저작 시트(`meta.pixelEnemySheet`)가 등록된 경우 `pixelEnemySheet()` / `battleFieldDom.applyPixelEnemySheet`가 번들보다 프로젝트 자산을 먼저 사용한다.
- **몬스터 수집 전용 종(`generated-enemy-sparkit-fire` 등):** `monster-collect-species` 하네스에서 사람이 선택한 별도 그림을 유지하며 일반 JRPG 적 시트와 섞지 않는다.

## 폐기와 하위 호환성 (`RETIRED_PIXEL_ENEMY_ALIASES`)

- **구형 ID 106종 호환 매핑 (`RETIRED_PIXEL_ENEMY_ALIASES`):** 2026-11-26 삭제된 106개 옛 3×3 번들 ID는 가장 가까운 현행 5×4 번들 시트 ID로 자동 해석된다.
  - 기존 저장 프로젝트·세이브·웹 내보내기가 깨지지 않지만, 폐기된 ID는 에디터 피커·카탈로그 목록에는 노출하지 않는다.
- **옛 정적 그림·생성기 제거:** 2026-10-02~10-03 정리로 구형 `starter/monster-*.png`, 구형 `generated/monsters/` 풀, 숫자 재색칠 생성기와 부분 일치 슬라임 폴백을 모두 제거했다. 종 정보가 없는 숫자 전용 레거시 ID(`enemy_extra_*`)는 `null`로 떨어지며 저자가 직접 그림을 지정해야 한다.
- **리소스 검증:** 자산 참조·시트/초상 일관성은 `scripts/content/audit-native-enemy-assets.mts`로 점검한다.

## RM2003 스킬 효과 계약 참고

`retroSkillCatalog.ts`는 클래스 스킬·효과 시트를 기존 도트 픽셀/레이어 계약(시전자 포즈 + 투사체/착탄 층 + 피격 + 효과음)으로 유지한다. 부족한 효과는 같은 1:1 도트/레이어 계약으로 보강하며, 비도트 고색상 시안으로 전체 대체하지 않는다.
