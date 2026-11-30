> 실시간 액션 전투(`system.actionCombat` + `map.actionCombat`)는 [runtime-action-combat.md](runtime-action-combat.md), 도트 측면 타격 접촉 계약은 [battle-impact-contact.md](battle-impact-contact.md), 공용 이동 프로그램·32종 전투 기믹은 [battle-motion-programs.md](battle-motion-programs.md), 캐릭터별 전투 동작은 [character-battle-motion.md](character-battle-motion.md), 배틀러 대기 애니메이션 절차는 [battler-idle-playbook.md](battler-idle-playbook.md)를 따른다.

## 활성 전투 스킨과 기본 아키텍처 (`retro2003` · `pokemon`)

- **등록된 활성 스킨은 둘뿐이다 (`src/battle/skins/registry.ts`):** `ACTIVE_BATTLE_SKIN_IDS = ["retro2003", "pokemon"]`, `DEFAULT_BATTLE_SKIN_ID = "retro2003"`. 예전 정면 스킨(`rm2000`·`classic`·`dragonquest`·`mother`·`mv`·`vxace`)과 유리 색 변형 측면 6종(`rm2003`·`octopath`·`chrono`·`bravely`·`ff`·`goldensun`)은 모두 퇴역했다. 저장된 구 ID 는 `resolveSkinId` (`LEGACY_SKIN_ALIASES`)가 `retro2003` 으로 풀고, `normalizeSystem` 이 제거하며 꾸밈 미설정 프로젝트는 `retiredSkinLookWindow` 로 가까운 창 색을 승계한다.
- **화면과 규칙은 한 쌍 (`src/project/battleMethod.ts` `applyBattleMethod`):** 측면 = `retro2003` + RM 규칙(`battleUiStyle`·`battleModel` 기본), 몬스터 수집 = `pokemon` + `gen1`. 자료집 전투 화면 탭과 조수 `set_project_settings` 모두 이 함수를 쓴다.
- **재진입 잠금 (`scene.running` + `setInputEnabled(false)`):** 전투는 DOM 오버레이일 뿐 Phaser 맵 `updatePlayScene` 이 계속 돌므로, 전투를 여는 모든 경로(`playSceneFieldSpawns`, `playSceneInterpreter`, `playSceneMovement`)가 직접 잠금을 걸고 `finally` 에서 해제한다.
- **불투명 씬 루트 & 필드 전용 흔들림:** `.battle-scene` 은 `background: #000` 으로 뒤 Phaser 캔버스를 가린다(`.battle-stage` 가 비율 여백까지 가림). 히트/크리티컬 플래시는 `.battle-field::after`(`15-juice-capture-fx.css`), 흔들림은 `.battle-scene.battle-screen-shake .battle-field` 자식에만 적용해 맵 타일 비침을 막는다(`test/runtime/battle-flash-map.spec.ts`).
- **입력 · IME · 커서 · 메뉴 기하 계약 (`src/player/battleDom.ts`):**
  - Z/Enter 확인, X/C/Escape 한 단계 취소(대상 → 서브메뉴 → 루트), 방향키 순환(비활성 행 건너뜀). 한글·일본어 IME `Process` 는 `keyboardEventKey` 가 `event.code` 로 복원한다. `battleDom.ts` 가 `commandCursorIndex` 하나를 소유하고, 루트 keydown 이벤트를 `WeakSet` 에 기록해 동기 재렌더 뒤 창 폴백의 중복 실행을 막는다. `player.ts` 는 `battle-scene` 을 모달로 취급해 ESC 가 필드 메뉴를 열지 않는다.
  - 커맨드·서브메뉴·대상 메뉴는 고정 행 높이(`--battle-command-row-height`) + 내부 `overflow-y: auto` 스크롤이며 `followTargetCursor()` 가 선택 행을 `scrollIntoView({ block: "nearest" })` 로 추적한다. 「뒤로」/「취소」는 패널 형제가 아니라 메뉴 내부 항목으로 둔다(`retro2003` 에서는 머리줄 오른쪽 `grid-row: 1` 에 앉히며 위/아래 순환이 대칭으로 거친다, `test/playerSuite.test.ts`).
  - `battleCommandDom.ts` `listedSkillIds` 는 사람 배우 스킬 목록에서 기본 공격 `skill_attack` 을 제외한다(몬스터 4칸 제외). 행 설명 `.battle-command-text small` 은 `MP n` 한 토막만 표시한다.
  - 프로젝트 커스텀 CSS `system.battleCommandCss` 는 `mountBattleCommandCss` 가 8,000자 제한·안전 속성 파서(URL/변수/at-rule 거부)로 패널 범위만 스타일한다.
- **전투 진입 그림 준비 관문 (`src/player/battleReadiness.ts`, `battleAssetPrefetch.ts`) & 진입 체감 800ms (2026-11-29):**
  - `loadMap` 끝에서 `battleAssetPrefetch` 가 맵의 조우·이벤트 트룹 그림을 유휴 시 2개씩 선로딩한다.
  - `whenBattleStageReady` 가 무대 인라인 `img`/배경 URL 을 디코딩하고(`BATTLE_READY_TIMEOUT_MS = 6s`, 이펙트 800ms · 겹 배경 1500ms 여유), `settleBattleTopPads` 로 첫 페인트 전에 `--battle-sprite-top-pad` 를 맞춘다. 대량 워밍업은 `deferUntilBattleReady` 로 관문 뒤로 미루고, 도트 시트/소리 예열은 현재 배틀러 기술만 (`retroBattleFxUrls`) 받는다.
  - 진입 커버(`src/player/battleTransition.ts`, `23-entry-exit.css`)는 플래시 180ms + 닫힘 210ms + 열림 240ms(복귀 열림 `BATTLE_TRANSITION_RETURN_MS = 460`, 커버 색은 항상 검정). 첫 홀드는 `BATTLE_ENTRY_FEEL_MS = 800ms` 에서 커버 소요 시간(`introElapsedMs`)을 빼 리빌과 겹친다(보스 홀드 `BATTLE_BOSS_INTRO_MS = 2000`, `BATTLE_INTRO_MS = 1200`). 결판 막타는 `BATTLE_DECISIVE_KILL_LINE_MS = 240ms` 뒤 `onResultPending` → `.battle-finale-stamp` + `BATTLE_RESULT_HOLD_MS = 900ms`.

## 도트 측면 전투(`retro2003`) · 진형 보정(`#5555`) · 적 시트(5×4 48종)

- **창 · HUD (`src/styles/runtime/battle-skins/_retro2003.css`, `_battle-look.css`):**
  - 아래 칸은 왼쪽 38fr 적 이름 창(내 차례에 명령 창 z 14 가 덮음) + 오른쪽 62fr 파티 상태 창 2열 고정. 파티 수치 칸은 `minmax(92px, max-content)` / `minmax(56px, max-content)` 로 4자리 HP 잘림을 막는다.
  - 스킬/아이템 하위 메뉴가 열리면 명령 창 폭을 넓힌다(`_battle-look.css` 의 `actor`/`keys`/`fan` 프리셋도 열린 동안 `left: 150px; width: 296px` 확장).
  - 넓은 무대(`calculateBattleStageWidth`, 640~854)와 정수 도트 배율(`calculateBattleAssetZoom` → `.battle-field` `--battle-asset-zoom`)로 16:9 화면에서 남색 여백과 픽셀 번짐을 제거한다.
  - 메뉴가 닫힌 ATB 충전 구간은 틱을 3배 가속(`BATTLE_IDLE_CHARGE_BOOST`). 도트 결과 판(`.battle-result-pixel`)은 왼쪽 58% 기둥 3창(머리/파티/전리품) 구성이며, 확인키로 보상 공개 → 레벨업 인원별 모달(`advanceBattleResultLevelUps`) → 닫기 순으로 진행한다. 승리 창 돈 단위 `G` 는 `.battle-currency-unit` 으로 UI 폰트 처리해 숫자 `6` 오독을 막는다.
  - 상태 배지는 `battleStatusLabel.ts` `stateBadgeLabel` 이 저작 상태 이름(≤4자 또는 CJK 첫 낱말 3자)을 `data-status-label` 에 심어 CSS 약어보다 우선 표시한다. 승리 띠는 `TroopRecord.victoryBanner` → `meta.terms.battleVictory` → 「승리!」, 명령 질문은 `meta.terms.battleCommandPrompt`.
- **진형 배치 및 후퇴 결과 보정 (`#5555`, 2026-11-30, `test/battleRetreatAndFormation.test.ts`):**
  - `src/battle/battlerPlacements.ts`: `RETRO_SIDEVIEW` 는 적 왼쪽(`x 34~150`, 발 `y 92~142`), 아군 오른쪽 사선 계단 `(222+24i, 82+18i)`. 4체 진형(`RETRO_ENEMY_FORMATIONS[4]`)은 `stagger` 를 `diamond` 보다 우선 선택한다. 포켓몬 스킨은 4체 이상일 때 `x = round(268 - i*156/(n-1))` 로 균등 배치한다.
  - `spreadEnemyFormation(seats, boxes, options)` 는 앞/뒷줄 구분 문턱 **`ROW_SEPARATION_Y = 20`** 을 기준으로 같은 줄(`|dy| < 20`)은 `allowed`(기본 0.12, 상시 이름표 있으면 0) 이하로 벌리고, 앞뒤 다른 줄(`|dy| >= 20`)은 원근 겹침 **`crossRowAllowed` (기본 0.55)** 를 허용해 4~5체 진형이 1열 가로줄로 터지지 않게 유지한다. 무리 전체가 `[minX, maxX]` 를 넘으면 상대 배치를 유지한 채 구역 안으로 비례 압축한다.
  - `src/player/battleFieldDom.ts`: 화면 폭에 따른 동적 우측 한계 **`retroEnemyMaxX(unitX)`** 를 적용하고, **`hasPersistentEnemyPlates(group)`** 로 대상 선택 중 잠깐 뜨는 일시 툴팁은 상시 이름표 판 측정에서 제외한다.
  - **후퇴(`escape`) 결과 화면 정상화 (`battleDirectorDom.ts`, `battleDom.ts`, `battleResultPlacement.ts`, `29-impact-contact.css`):** 후퇴 결과 문구는 `"무사히 전투에서 빠져나왔다."` 를 표시하고 패배 플래시(`battle-flash-defeat`)·패배 효과음을 발화하지 않는다. `keepResultPanelOffParty` 는 비도트 `"victory"` 결과 창에만 왼쪽 밀기를 적용해 후퇴 창이 적 위로 치우치지 않게 하며, 후퇴 결과 중 `.battle-field` 를 디밍하고 적 이름표/크롬을 숨긴다.
- **적 표시 크기 & 큰 보스 무대 (`src/player/battleEnemyFit.ts`, `battleFieldDom.ts`):**
  - `EnemyRecord.battleScalePercent` (10~300%)는 `--battle-enemy-scale` 로 적용하고, 100% 초과 또는 도트 셀×배율 > 96 이면 `--battle-enemy-fit` 으로 필드 안으로 균일 축소한다.
  - 셀 ≥ `BIG_BOSS_PIXEL_CELL`(128) 적이 있으면 `data-battle-big-boss="true"` 를 달아 `--battle-stage-skin-inset-top` 을 8px 로 낮추고, 명령/대상 선택 질문 윗창을 접어 보스 머리가 가리지 않게 한다(도주 불가 알림·한 줄 기술 도움말은 유지).
- **도트 적 시트 — 5×4 20칸 48종 (`src/assets/pixelEnemySheets.ts`, `#5277`):**
  - `public/assets/generated/pixel-enemies/` 는 현재 **48종**의 5×4 20칸 시트(`PIXEL_ENEMY_SHEETS` 48항목)를 보유하며, 폐기된 구 3×3 106종 ID 는 `RETIRED_PIXEL_ENEMY_ALIASES` 로 가장 가까운 5×4 시트에 호환 매핑된다. 상세는 [native-enemy-retirement.md](native-enemy-retirement.md) 및 [asset-store.md](asset-store.md) 「20칸(5×4) 시트」.
  - `project.assets.uploaded[id].meta.pixelEnemySheet` 가 있으면 프로젝트/스토어 시트를 번들보다 우선 사용한다. 20칸 시트의 휴식 칸 우선순위는 `guard > stunned > weak > enrage > idle` (16칸 `4x4` 시트는 깜빡임 방지를 위해 HP≤25%에서도 일반 대기 루프 유지).
  - **걷기 칩으로 서는 적 (`EnemyRecord.walkChip`):** `{ characterResourceId, characterIndex }` 가 있으면 측면 전투에서 오른쪽 보기 걷기 칩(`appendWalkChipBattler(..., "right")`)으로 서며 `battleScalePercent` 는 `--battle-walk-chip-k` 로 발 바닥선을 고정한 채 스케일한다.
  - **적 몸짓 엔진 (`src/player/battleEnemyStillMotion.ts`, `system.enemyStillMotion`):** `all`(기본)|`stillOnly`|`off`. 현재 허용 목록 `ENEMY_MOTION_RECORD_IDS` (`enemy_fs_wolf`, `enemy_fs_boar`)에 대해서만 `full`(단일 그림 숨쉬기·달려듦·피격·쓰러짐) 또는 `translate`(`composite: "add"` 로 기존 포즈·진동에 가산) 모션을 적용한다(`prefersReducedBattleMotion` 시 비활성).
- **파티 배틀러 시트 · 겹 배경:**
  - 걷기 칩 전투 시트(`src/assets/charsetBattlers.ts`, 144×384 24포즈 `EXTENDED_POSE_FRAME`)와 `party-pixel` 시트는 [character-battle-motion.md](character-battle-motion.md) · [battler-idle-playbook.md](battler-idle-playbook.md) 참조. `resolvePartyBattleCharset` 은 일반 오버월드 걷기 시트가 `battleCharacterResourceId` 에 잘못 들어간 경우 대응 전투 칩이나 폴백으로 보정한다.
  - 겹 배경(`src/assets/battleSceneryCatalog.ts`, `src/player/battleScenery.ts`, `26-battle-scenery.css`): 5바이옴(`plains`/`forest`/`cave`/`snow`/`desert`) 4층 패럴랙스. `layeredSceneryOwnsBackdrop` 이 참이면 단일 배경을 비우고 4층 로드 완료 후 표시한다(실패 시 `data-backdrop-fallback-url` 폴백). `resolveBattleBackdrop` (`src/battle/battleBackdrop.ts`) 우선순위: 명시 오버라이드 → 트룹 → 지형 태그 → 맵 지명/던전/실내 칩셋(`interiorBattleBackground` → 동굴) → 숲 기본. `system.battleBackdrop: "field"` 또는 맵/트룹 배경 `battle-scenery-field` 면 진입 직전 Phaser `renderer.snapshot` 으로 필드 배경 제자리 페이드(180ms)를 사용한다.

## 전투 연출 · 도트 스킬 안무 · `pixelfx` · 타격감 · 효과음

- **도트 스킬 연출 카탈로그 & 레코드 (`src/assets/retroSkillCatalog.ts`, `src/player/retroSkillChoreography.ts`):**
  - 조회 우선순위 `resolveSkillChoreography`: ① 스킬 ID 자체 계약(`retroClassSkills`·`retroMonsterSkills`) → ② `SkillRecord.retroChoreographyId` 가 가리키는 프로젝트 레코드(`database.skillChoreographies`, `chor_*`) → ③ 빌린 기본 계약 → ④ 폴백 자동 추천(`recommendRetroChoreography`).
  - 한 행동(`actionId`)의 다중 대상·다단 타격은 `planFor` 가 하나의 계획으로 묶고, `aside: "hpCost" | "drain" | "recoil"` 은 대상·타수에서 제외해 0ms 에 숫자만 띄운다.
  - B단계 손잡이: `speed`(0.5~2, 타임라인 분할), `weight`(`light`/`normal`/`heavy`, 히트스톱 0/112/211ms), `tint`(9속성 팔레트 `retroChoreographyTints.ts`), `screen`(`shake`/`flash`/`dim`/`cutIn`).
  - 상태 오라 `StateRecord.battleAura` (`src/assets/battleStateAuras.ts`, `28-retro-state-aura.css`): 최대 3개(`resolveBattlerAuras`), `fitAuraLayerToSprite` 로 스프라이트 불투명 픽셀 상자에 정렬.
  - `pixelfx` 코드 효과(`BattleAnimationRecord.pixelFx`)는 [pixelfx-effects.md](pixelfx-effects.md), 공용 이동 프로그램·32종 기믹은 [battle-motion-programs.md](battle-motion-programs.md) 참조.
  - `BattleAnimationFrame.hold?` (1~16, `src/battle/animationTiming.ts`): 기본 프레임 시간(120ms, 생성 이펙트 75ms)의 배수 유지. 생성 이펙트 시트는 384×384 `sheet.assetScale = 0.5` (`test/generatedEffectSheets.test.ts`; 셀 오프셋 `cell.x/y` 는 항상 RM 단위 `BATTLE_ASSET_PIXEL_SCALE = 2`).
- **SNES 전투 연출 (2026-10-02):**
  - 적 쓰러짐 `EnemyRecord.collapseEffect` (`pixelBreak` 0.9s / `bossSink` 1.8s / `flash` 0.56s / `instant`, `src/player/battleEnemyCollapse.ts` + `battleSpriteSnapshot.ts`): await 전에 계산 스타일·BCR 스냅샷을 뜨고 도트 적은 dead 대신 hit 칸에서 분해를 시작한다. 막타 시 시퀀서가 `collapseHoldMs`(최대 2.2초)만큼 결과 창을 미룬다.
  - `TroopRecord.backdropLayers` (최대 4층, `fog`/`clouds`/`mist`/`rain`/`snow`/`embers`/`stars`/`lightRays` 또는 저작 그림), `BattleAnimationRecord.blendMode` (`MutationObserver` 로 `.battle-animation-layer` 에 적용), `system.displayFilter` (`scanlines`/`crt`).
- **타격감 층 (`22-hit-feel.css`, `src/player/battleHitFeelDom.ts`, `system.battleHitFeel`):**
  - `impact`(기본, JSON 생략) | `light` | `calm`. 도트 측면의 표시 시계 정지·접촉 섬광·반동 정본은 [battle-impact-contact.md](battle-impact-contact.md).
  - 팝업은 히트스톱 정지 대상에서 제외해 0% 부터 불투명 표시, `battle-hit-shake` 는 이펙트의 `battle-screen-shake` 와 별도 클래스로 충돌을 막는다. 평타 착탄 160ms(`SWING_LEAD_MS`) 전 베기 궤적 + 휘두름음, 타격음 아래 저음 `thud`, 아군 피격 흔들림 하한 heavy. `calm` 은 흔들림·번쩍임·파편을 끄고 숫자·HP·점멸만 유지.
- **전투 연출 설정 (`system.battleStaging`, `src/project/battleStaging.ts`):**
  - `enemyLunge` (`fast`|`normal`|`classic`, `EnemyRecord.lungeSpeedPercent` 25~300), `comboCutIn` (`faces` 1650ms | `band` 900ms | `off`, `battleComboCutIn.ts`), `comboFx` (`spectacular`|`simple`, 느린 화면 0.3× 420ms), `skillHint` (`line` 한 줄 `skillHelpOneLiner` | `window` 팝업 창), `pace` (`quick` | `steady` `motionTempo × 0.75` + `interludeScale = 1`), `revealWeakness` (`never` | `afterDiscovery` | `always`), `effectivenessFeedback` (`show` | `hide`).
- **효과음 자리 & 전투 오디오 (`src/player/battleJuice.ts`, `battleSeSlots.ts`, `footsteps.ts`):**
  - 우선순위: 세션 덮어쓰기(m2) → `project.system.seCues` → 구 저작 칸(`battleDefeatSeResourceId` 등) → 몬스터 세트/내장 RTP → 합성.
  - `hit-actor` → `actorDamage` → `damage`, `boss-collapse` → `bossCollapse` → `faint`, 기술 시전 → `magic-<속성>` → `cast`. 필드 발소리는 지형 `footstepSoundResourceId` → `footstep-<표면>` (180ms 쿨다운, 45%).
  - 전투 BGM(`system.battleBgmResourceId`)·승리 ME(`battleVictoryMeResourceId`) 복귀 시 `playSceneBattle` 이 전체 `BattleAudioSession`(볼륨 포함)을 복원한다(`test/battleResultTransitionFailure.test.ts`). **종국 패배(`canLose=false`)에서는 게임 오버 아래로 필드 BGM 을 되살리지 않고 채널만 정지한다.**

## 전투 규칙 엔진 · 턴/게이지 · 타겟 · 광역기 · 약점 발견 · 결투

- **흐름 (`system.battleFlow` / `troop.battleFlow`):** 기본 `"strict"` (라운드별 아군 명령 수집 → 민첩 순 실행, 교착 상한 `STRICT_MAX_ROUNDS = 200`, `wait`/`m2-108` 미지원) vs `"gauge"` (반실시간 ATB 충전; 전원 `freezesGauge` 시에만 시뮬레이션 시계로 쿨다운·상태 진행).
  - `turn` = 완료된 행동 사이클 수(strict 라운드 +1, gauge 전원 1회 소비 시 +1). `defending` 은 두 흐름 모두 다음 자기 행동까지 유지한다. `actorCommandLegality` 가 대상 선택 전과 실행 시 양쪽을 일관 검사한다.
  - `strict` 에서는 명령 실행 직전 행동불가·스킬 쿨다운/침묵/MP 를 재검사하고 무효 시 자원 소비 없이 폐기한다. 단일 대상이 그사이 쓰러졌으면 같은 편 다음 생존자(`nextLivingBattler`)로 전환한다.
- **타겟 · 스킬 적법성 · 자원:** `src/battle/battleTargetResolver.ts` 가 `SkillRecord.scope` (`self|ally|allAllies|enemy|allEnemies`)를 보존한다. `src/battle/battleSkillUse.ts` 가 MP 비용 `max(0, trunc(flat) + floor(maxMp * percentMax / 100))` 와 `halfMpCost` 를 단일 계산한다. 회복 타임라인은 `resource: "hp" | "mp"` 를 들고 내려와 MP 회복·피해가 HP 원장에 섞이지 않는다(`stateRecovery` 도 healing 분류). 상태만 바꾸는 약은 HP/MP 변화 없을 때 0 회복 줄을 남기지 않는다.
- **광역기 묶음 (`src/player/battleSequencer.ts`):**
  - `collectTargetGroup` 이 같은 `actionId` 의 다중 대상 피해/회복을 한 번의 애니메이션·동시 착탄(`BATTLE_GROUP_IMPACT_STAGGER_MS = 0`)·요약 1줄로 묶는다. `collectSupportGroup` 과 `collectStateRun` 이 다중 대상 보조기·연속 상태 변화를 묶어 4인 버프의 긴 반복을 줄인다.
  - 피격 해제(`pendingHitWakes`)는 타격 엔트리 뒤에 기록하고, 쓰러뜨린 타격의 부가 상태·능력 단계는 걸지 않는다(`staysDown` 대상의 전투 종료 해제도 생략).
- **피해 배율 · 무기 공명 · 약점 발견 · 결투:**
  - `EnemyRecord.damageTypeRates` (`{ physical?, magic? }`, `effect.statistic === "mind"` 가 magic) 및 `StateRuntimeEffects.damageTypeRates`(최댓값으로 덮어씀, `battleElementModifiers.damageTypeMultiplier`).
  - `EquipmentRecord.damageDealtPercent`/`damageTakenPercent` (−90~300, 하한 0.1, `gimmickDamageMultiplier`). `SkillRecord.weaponAffinity { elementIds?, bonusPercent }`. `StateRuntimeEffects.maxTurns` (0~9 상한).
  - **약점 발견 (`src/battle/weaknessDiscovery.ts`):** 아군→적 타격 시 속성·물리/마법 배율(`effectivenessParts`)을 `PlaySession.knownWeaknesses` 에 직접 기록(패배/도주에도 보존, 세이브 왕복). 첫 발견 시 「약점/저항/무효 발견!」, 이후 대상 선택 시 `revealWeakness` 설정에 따라 칩/목록 표시.
  - **저작 전투 규칙 (`battle/damageFormula.ts`):** 비-JS 안전 수식(`power`, `a.*`, `b.*`, ≤512자, 중첩 ≤32)이 방어 포함 기본 피해를 대체. 선택 `criticalRate`/`criticalMultiplier`/`cooldownTurns`/`hitSequence`(1~16), 조건부 `EnemyRewards.drops?`(장비 ID 포함), AI 조건 `combatConditionMet`, 물리 전용 대열 배율 `formationDamage`. 완료된 타임라인은 세션 전투 기록(`Esc → 기록 → 전투 기록`)에 보관된다.
  - **적 대상 추첨 & 부활약 (`battle/enemyTargetDraw.ts`):** 단일 피해 계획에 한해 도발 필터 뒤 막타 가능 후보 우선, 없으면 점수² 비례(최소 15%). `deadOnlyItemResolution` 이 전투 부활약 대상을 쓰러진 아군으로 좁힌다.
  - **결투 규칙 (`TroopRecord.duel`, `src/player/battleDuel.ts`):** `yieldAtPercent`, `playerYieldAtPercent`(항상 비치명 패배), `forfeit`(도망→기권 100% 성공), `roundLimit`(남은 HP 비율 합 판정), `noItems`. 헤드리스 `simulate_battle` 동일 지원.
- **이도류 · 명령 우선순위 · 공통 이벤트 명령 · AI · 이름 구분:**
  - 명령 우선순위: 전투 중 오버라이드(`m2-092`) > `ActorRecord.battleCommandIds` > 직업 `battleCommands` > 기본 5명령. `kind: "commonEvent"` 명령은 `battleEvents.queueCommonEvent` → 합성 페이지 `command-common-event:<id>` 로 트룹 이벤트보다 먼저 실행한다.
  - 이도류는 `EquipmentRuntimeEffects.attackSwings` 로 무기별 공격력·속성을 개별 적용(`검+단검 = 검 1타 + 단검 1타`), `doubleAttack`/`attackAll` 과 조합.
  - `disambiguatedBattlerName` 이 동명 적 ` 1`/` 2` 접미를 단일 공급하고 `src/util/josa.ts` `hasBatchim` 이 끝 아라비아 숫자 발음으로 조사를 맞춘다.
  - `AUTO`(`src/battle/battleAuto.ts`)와 적 AI 는 세션 주입 RNG 만 사용한다(타입 상성 게임에서 동점 시 유리한 기술 우선). `floorActorExperience` 가 레벨 > 1 시작/합류 시 EXP 를 해당 레벨 누적 바닥 이상으로 보정한다.

## JRPG 확장 기믹 · Chrono Trigger · FF6 · 명작 공백

- **차지 · 게이지 밀기 · 변신 · 소환:**
  - `SkillRecord.chargeTurns`(1~3, 예고 줄엔 `skillId` 생략, `pendingCharges`) & `chargeBreak`(피해/속성/상태로 충전 끊기·휘청거림).
  - `SkillRecord.gaugeShift`(−100~100, gauge 흐름 전용), `StateRuntimeEffects.transformResourceId`(`data-battle-form`, 배지 `FRM`), `SkillRecord.summonResourceId`(`party-pixel-*` 연출 소환).
- **반응·표적 상태 7종 (`StateRuntimeEffects`, gen1 비활성):** `counterChance` (`state_counter`, 행동당 1회·연쇄 금지), `taunt` (`state_taunt`, 후보 좁힘), `cover` (`state_cover`, HP≤25% 동료 대신 피격), `evasionChance` (`state_evade`), `reflect` (`state_reflect`, 단일 마법 1회 반사), `reraisePercent` (`state_reraise`, 아군 전용·자동 부활 최우선), `doomTurns` (`state_doom`, N회 upkeep 후 즉사 — 즉사 기술은 `state_death` add 대신 이것을 사용).
- **Chrono Trigger 계열:**
  - **연계기:** `SkillRecord.comboActorIds` (2~4명), `comboRequires` (해금 스킬), `comboCombinedStats` (공격·마력 합산), `comboSwitchId`, `comboMpCosts` (참가자별 MP), 루트 `actor-command-combo` 메뉴 및 `holdForCombo` (gauge wait 에서 동료 대기). `SkillRecord.exploitStates` (특정 상태 대상 추가 피해·소모).
  - **위치 범위기 & TP:** `SkillRecord.area { shape: circle|line, radius }` (`areaTargets`). `EnemyRewards.tp` → `PlaySession.actorTechPoints` → `computeTechPointLearning`.
  - **Active/Wait ATB & 상태/반격/자동부활/적이동/온필드:** `system.atbMode` (`PlayerPreferences.atbMode` > `system.atbMode` > `wait`) & `atbSpeed`(1..8). `freezesGauge` / `physicalDefenseMultiplier` / `magicDefenseMultiplier` / `forcedAction: "attackRandom"` / `elementRates`. `EnemyRecord.reactions` (피격 후 반격, `trigger: "onDeath"` 최후의 일격 포함). 장비 `effectFlags.autoRevive` (전투당 1회). `m2-218-move-enemy` 및 `EnemyActionPattern.moveTo`. `onFieldEnemyPoint` / `onFieldPartyPoint` 및 `hideOnFieldSprites`.
- **JRPG L3 자원 · 감정 · 장비 부여:** `system.limitGauge` + `limitSkill`, `system.resource2` + `resource2Cost`, `system.partyGauge` + `partyGaugeCost` (`src/battle/battleGauges.ts`, `battleGaugeHud`). `StateRecord.emotion` + `system.emotionCycle` (`src/battle/battleEmotion.ts`). `system.weaknessExtraAction`. `EquipmentRecord.grantsSkillIds` / `grantsCommand`, `ItemUpgradeRule.target: "equipment"`.
- **FF6 계열 (`src/battle/battleEsperAp.ts`, `battleTeams.ts`, `battleSpecialEffects.ts`):**
  - 마석 AP 영구 습득(`EquipmentRecord.apGrants`/`apRate`, `EnemyRewards.ap` → `actorApProgress`/`learnedViaAp`), 레벨업 보너스(`levelUpBonus` → `actorParamBonuses`), `SkillRecord.oncePerBattle`, 장비 부위 호환 `equipsAs`.
  - 팀 교대 전투(`system.battleTeams` 2~4팀, `teamSwapCost`: `free|gauge|turn`, `performTeamSwap`, `battleTeamSwapDom.ts`, 활성 팀 전멸 시 자동 순환·전 팀 전멸 시에만 패배).
  - 특수 효과: `sketch`(적 기술 흉내), `rage`(몬스터 행동 자동 반복·`actorRageEnemyIds` 64종), `shuffleParty`/`forceSwitch`, `invertHealing`(좀비), 트랜스(`limitGauge` + `StateRuntimeEffects.grantSkillIds`).
- **기타 명작 공백 옵션:** `BattleStartFormation`(`normal|preemptive|backAttack|pincer|surprise`, `battleFormationRoll`), `ActorOptions.autoBattle`/`autoTactic`, `StateRuntimeEffects.incapacitates`(전원 행동불가 패배), `damageToMpRate`, `system.escapeBonusPercent`, `steal`/`scan`/`learnEnemySkill`/`randomSkillFrom`, `SkillRecord.inputSequence` (`battleInputSequence.ts`, `24-input-prompt.css`), 다부위 적 `TroopMemberRecord.partOf`/`partTag`/`requiresPart` & `StateRecord.disablesEquipSlot`, `system.battleRollingHp` (`src/player/rollingHp.ts`), `TroopRecord.backdropAnimation` (`battleBackdropMotion.ts`), `m2-046` 화면 색 필터(`saturation`/`grayscale`/`sepia`), `system.battleFanfare` (`battleFanfareDom.ts`), `TroopRecord.afterBattle` (`src/player/troopAfterBattleRunner.ts`, `src/project/troopAfterBattle.ts`).

## Gen1 · 포켓몬/에메랄드 전투 규칙과 연출

- **카트리지 규칙 (`system.battleModel: "gen1"`, `src/battle/gen1/{rng,damage,capture,status}.ts`):**
  - `strict` 순서: 교체 → 필드 명령 → `movePriority` → 마비 반영 스피드. `resolveGen1DamagingMove` 가 중첩 floor, 255 초과 1/4 스케일, 급소 레벨 치환(단계·화상 무시), STAB, 타입별 floor, 217..255 난수, 100% 명중의 255 빗나감, 발버둥(Struggle)을 구현한다. `typeChart.gen1CanonicalTypeForId` 가 영문·한국어 타입명을 모두 인식한다.
  - `attemptGen1Capture`: 볼 등급(`poke|great|ultra|master`) + 조건부 볼(`src/battle/captureBalls.ts`: `type`/`firstTurn`/`turns`/`repeat` + `MonsterInstance.caughtBallId`) + 상태 오프셋 + 흔들림 판정. 트레이너전·`uncapturable` 에서는 가방 목록과 엔진 모두 포획을 차단한다.
  - 주요 상태(`gen1MajorStatus`: `poison|burn|sleep|freeze|paralysis|toxic`, 맹독 1/16×카운터 1→15, 교체 시 초기화, 타입 면역, 얼음은 불꽃 화상 기술 또는 `recoverNaturallyChance`/`thawChance` 로 해동) 및 휘발 상태 `volatileStatus: "confusion"` (2~5턴, 절반 확률 위력 40 자해).
  - **능력치 단계 −6..+6 (`src/battle/statStages.ts`, `test/statStages.test.ts`):** 7스탯(`attack`/`defense`/`spAttack`/`spDefense`/`speed`/`accuracy`/`evasion`), 교체/종료 시 초기화, 상태 배율과 곱셈 중첩, `.battle-stage-pill` 표시.
  - **특성 (`src/battle/abilities.ts`):** `MonsterSpeciesRecord.ability` 7종(`immuneType`/`resistType`/`boostLowHp`/`immuneStatus`/`contactStatus`/`statMultiplier`/`endure`), gen1 피해·예측 공유.
  - **지닌 도구 (`src/battle/heldItems.ts`):** `ItemRecord.heldEffect` 5종(`healBelow`/`cureStatus`/`boostType`/`endureOnce`/`regen`) + `MonsterInstance.heldItemId` (소모품은 전투 후 인스턴스에서 제거, `.battle-held-pill`).
  - **날씨 (`src/battle/weather.ts`):** `SkillRecord.weather` 4종(`sun`/`rain`/`sandstorm`/`hail`, 기본 5턴, 전투 로컬).
  - **기술 규칙 어휘 (`src/project/skillBattleRules.ts`):** `fixedDamage`(gen1 전용), `multiHit`(2~5), `recoilPercent`(`aside:"recoil"`), `flinchChance`(strict 라운드 전용).
- **포켓몬/에메랄드 연출 및 UI (`20-pokemon-skin.css`, `21-gen1-hud-type-badge.css`, `battlePokemonMotion.ts`, `pokemonMoveMotion.ts`):**
  - **3세대 2박자 타격 (`battlePokemonMotion.ts`):** 접촉(제자리 좌우 떨림 + 8프레임 고정 착탄 별) → 피해(13프레임 뒤 상성 타격음 + 8회 깜빡임 `pokemonDamageBlink` + HP 상자 진동 `pokemonHudBuzz` + 일정 속도 HP 감소 `--pkmn-hp-drain-*` + `countPokemonHp` → `deferDefeat` 로 HP 0 도달 후 기절 연출 및 결과 문장 표시). `battleAnimationLeadPlan` 이 접근 구간에 맞춰 이펙트 선행/스킵을 정렬하고, `fadeBattleCue` 가 결정음 꼬리를 거두며, 동일 샘플 80ms 중복은 신호(cue) 우선.
  - **기술 움직임 7종 (`pokemonMoveMotion.ts`):** 접촉·발사체(`spriteEmitPoint`)·현장 발생·범위·능력 올리기·상태 걸기·회복.
  - **포획 연출 & 도감 등록:** 주인공 뒷모습(`battle-trainers/<role>/back.png`)이 구슬 투척 → 흡수·흔들림·잡힘/탈출 → `monsterCampaign.dexRegisteredText` 도감 등록 문장(승리·도주 커밋 시 `mx_caught_` 기록). 야생 도망 무적·벌레퇴치·탈출 로프는 [monster-expedition.md](monster-expedition.md), 연막탄은 `SkillRecord.type === "escape"`.
  - **트레이너·야생 인트로 & 에메랄드 표면:** `emerald-runtime-surfaces.md` 참조. `trainerBattle` 은 팀 이름으로 「승부를 걸어왔다!」, 야생은 `stripWildNamePrefix` 로 「야생의 야생 …」 중복 제거. `emeraldTrainerIntro` + `src/player/trainerPictureSize.ts`(64×64, 64×96, 128×128, 128×192, 화면 폭 128px 고정)가 트레이너 초상을 렌더하며 `webExportAssets` 가 동일 크기를 수집한다.
  - **하네스 몬스터 그림 & 교체/레벨업/EXP:** `harness-monster-<종>-<front|back>` (`src/assets/harnessMonsterArt.ts`)와 `MonsterSpeciesGraphic.backResourceId` 를 우선 사용한다. Gen1 적 교체 시 `retainDepartedEnemies: sequenceBusy` 로 연출 중 노드를 보존하고 시퀀스 종료 뒤 이전 적 HUD 를 정리한다. `battleDirectorDom.expGaugeProgress()` 가 `monsterCollection.instances` 로 EXP 게이지를 미리보며, 에메랄드 승리 뒤 `emeraldMoveLearnScene.playEmeraldMoveLearns` 가 4기술 초과 시 배우기/잊기 장면을 연다(`unforgettable` 보호). `canEscape: false` 에서는 확인키 시 `emeraldNoEscapeLine` 이유를 안내한다.
  - **더블 배틀(2대2) 설계 메모 (미구현):** 현재 `gen1` 경로는 `singleFileEnemies` 로 1대1 고정이다. 향후 옵트인(`activeSlots >= 2`) 확장 시 ① `singleFileEnemies` 조건 완화 ② 대상 선택 개방 ③ 범위 감쇠(`system.doubleBattle`) ④ 칸별 강제 교체 ⑤ 에메랄드 2칸 HUD 순으로 분리 구현한다.

## 트룹 전투 이벤트 · 입구 검증 · 스냅샷 소유권 · 보상 정산

- **입구 검증 (`src/project/battleAdmission.ts`, `commandBattle.ts`, `playSceneBattle.ts`):**
  - 트룹 누락·빈 트룹·빈 몬스터 파티는 타입 오류를 내며(변수 트룹 ID 조회 실패 시 고정 트룹 폴백 금지), 전경 이벤트는 `runtime-error`(출하 `playSurface.css` 역스케일 칩)를 띄우고 종료한다. 결과 확인 시 퇴장 전환 예외도 같은 실패 경계로 처리해 프로미스·전경 잠금 누수를 막는다.
- **트룹 전투 이벤트 (`src/battle/battleEvents.ts`, `battleM2CommandExecutor.ts`):**
  - M2 `m2-098`~`m2-108`(적 HP/MP/상태, 인카운터, 배경 변경, 애니메이션, 재귀 페이지, 중단, 강제 도망, 추가 행동), `playAudio`/`stopAudio`(채널별 분리), Tier-1 `label`/`gotoLabel`/`loop`/`breakLoop`(상한 10,000회), `changeEquipment`/`promoteActor`(`refreshActorBattlerDerivedStats` 공유), `changeLevel`/`changeFriendship`/`timer` 를 실행한다.
  - 빈 `commands` 페이지는 부작용 없이 실행(암묵 상태 폴백 없음). `span: "turn"` 은 라운드당 1회 보장, `runOnce` 생략 시 `span === "battle"`, 적 HP 조건 `enemy-N` 은 N번째 편성 슬롯을 가리킨다.
  - **순차 정지 & 취소 (`eventPause` / `eventChoice` / `BattleRuntime.cancel()`):** `wait`/`inputWait`/`text` 는 `snapshot.eventPause` + `resumeEventPause(id, response)` 로 선행 타임라인 배출 뒤 원시 길이대로 순차 실행하고(선택지는 `eventChoice` + `resumeEventChoice`), `BattleRuntime.cancel()` 은 결과 없이 `playBattle → null` 로 정리한다. 헤드리스 시뮬레이션은 `choice`/`inputWait` 에서 `BATTLE_EVENT_INPUT_REQUIRED` 를 던진다.
  - **쓰기 집합(write-set) 정산:** `timerWrites`·`friendshipWrites`·`relationshipWrites`·대화 설정 변경분은 전투가 실제 기록한 키만 승리·도주·`canLose=true` 패배에서 세션으로 되돌린다(`canLose=false` 패배·취소는 미반영).
- **스냅샷 소유권 & 전술 전투 (`#2586`):** `runtime.snapshot()` 은 `roundLogs`/`eventLogs`/`capturedMonsters`/`rewards`/`eventState` 를 복사해 반환해 외부 변이가 런타임에 새지 않는다. `playSceneTactics.playTacticsBattle` 도 씬 `shutdown`/`destroy` 시 리스너를 떼고 `null` 종료하며 게임 시계를 정지한다.
- **로그라이크 · 포획 승리 · 회복약 · 보상 정책:**
  - 전투 진입 시 `session.roguelikeRun` 을 읽기 스냅샷에 복사한다(`runControl` 은 트룹 명령 미지원).
  - 포획만으로 모든 적이 사라진 경우 승리 처리하되(처음부터 전원 숨김 트룹 제외) 포획된 적은 EXP/골드/드롭에서 제외한다. 포획 커밋·볼 소모는 퇴장 연출 완료 뒤 수행한다.
  - 몬스터 파티 전투 회복약은 `battleItemEligibility.ts` `isBattleItemUserEligible` 를 공유한다. 필드 메뉴 아이템의 `add` 상태 효과는 `src/player/playerItemUse.ts` 가 세션 `battle` 난수 스트림으로 판정한다. 여관 숙박(`playSceneCommerce.ts`)은 파티 전 상태를 해제한다.
  - `system.rewardPolicy`: `participationOnly`, `levelGapPenalty`(5+차 50%, 10+차 10%), `expSplitAlive`(생존 참전자 균등 분배, `monsterExpPlan`), `expShare`(벤치 절반).
  - 상태 저항률 등급은 A=100, B=80, C=60, D=40, E=20(생략=100%).
