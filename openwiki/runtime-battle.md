## 폴른 스타 몬스터 시트 다시 그리기 — ChatGPT 웹 GIF (fs-monster-regen, 2026-11-09)

오너: 「기존 몬스터들 이미지는 다 삭제하고 새로 만들라」. `src/project/flagship/fallen/monsterSheets16.ts`(29항목, 모두 5×4 20칸)를
아래 경로로 바꾼다. 원본·판정은 `tiledata/fs-monster-regen/<종>/`(chatgpt.gif·sheet-5x4.png·reference.png·meas/check/judge.json)와
`manifest.json`(sha256)에 있다.

- **생성:** 지금 대기 칸(idle_a)을 bbox 로 잘라 600px 안팎으로 확대한 자홍(#FF00FF) 바탕 참조 → ChatGPT 웹(원격 로그인 크롬 CDP)에
  「9프레임 GIF: idle A·B(들숨)·C(날숨)·windup·move·attack·recover·hit·knocked out」. 몸이 자홍과 겹치는 종(덤불거미)은 초록(#00FF00) 바탕.
- **축소(코드만):** 한 배율(대기 a 를 옛 대기 크기에 맞추고, 어느 칸이든 넘치면 줄임) → unfake mode 축소 → 옛 idle_a 팔레트로 잠금 →
  2% 미만 떨어진 조각 제거 → 대기 세 칸을 몸 높이 순(a 가장 높음, c 가장 낮음)으로 정렬(엔진 대기 루프가 a→b→c→b, `27-retro-motion.css`).
  b 가 a·c 와 3px 미만이면 a 를 세로로 눌러 가운데 높이의 b 를 만든다. 칸 9~19 는 가장 가까운 자세(9·15→move, 10·19→windup, 11·17→attack, 12·16·18→hit, 13→idle_c, 14→idle_a).
- **설치 조건:** 출하 플레이어(`dist/export-player`) 실전투 캡처 + 8ms 칸 기록기에서 대기 세 쌍 모두 몸 3px 이상·xor 6% 이상, 공격^피격 ≥ 15%,
  쓰러짐 높이 < 대기 0.8, 자홍/초록 테두리 0, 알파 0/255, 20칸 채움, 크기, 페이지 오류 0 — 그리고 `claude -p --model claude-opus-5-5 --effort medium`
  적대 눈 판정 통과. 3번 실패하면 옛 시트를 둔다.
- **엔진 몫(그림으로 못 고침):** 공격 칸이 히트스톱 110ms 만 보이던 것과 128칸 골렘 머리가 공격 때 메시지 띠에 가리던 것은
  #4491(enemy-attack-hold 레인)이 고쳤다(공격 칸 약 200ms, 큰 적 dy 를 띠 아래로). 그 전 판정은 공격 칸을 시트로 봤다.
- **등불해파리·서리예티:** 시트만 있고 적이 없어 게임에 안 나왔다. 해파리는 1막 옛 수로(`enemy_fs_jelly`, `troop_fs_stream_jellies`, `fs_forest_stream` 조우 무게 2),
  예티는 얼음 호수(`enemy_fs2_frost_yeti`, `troop_fs2_frost_yeti`, 필드 적 `ICE_SPOTS.yeti` (52,37)). 둘 다 필드 걷기 그림이 없어
  보이는 적은 선두 그림을 쓰는 `place_field_enemy` 규칙 때문에 장어·서리늑대가 부대 선두다. 번들 시트가 없는 그림은 적을 만들기 전에
  `installFallenMonsterArtWithoutBundle`(monsterArt16.ts)로 먼저 설치한다 — 안 그러면 도구 무결성 검사가 「monsterResourceId 가 존재하지 않습니다」로 막는다.

## pixelfx 코드 효과 애니메이션 (2026-10-31)

`BattleAnimationRecord.pixelFx?: PixelFxSpec` 가 있으면 셀·시트 대신 pixelfx 코드 효과(232종, MIT)를 앵커에 2배로 튼다(`battleAnimationDom.ts` `startPixelFxPlayback`).
길이는 `pixelFxBattleDurationMs`(한 번 효과 = 효과 길이, 반복 = 1.2초, 박자 상한 1.6초), 대상이 무대 왼쪽 반이면 자동 뒤집기, 도트 측면 스킨에서도 보인다.
계약·파일·실측은 `openwiki/pixelfx-effects.md`.

## 프레임 hold — 전투 애니메이션 한 프레임을 길게 (2026-10-31)

`BattleAnimationFrame.hold?`(1~16 정수, 생략 = 1)는 그 프레임을 기본 프레임 시간(120ms, 번들 생성 이펙트 75ms)의 몇 배 동안 보이는가다. 1 은 저장하지 않아 옛 레코드는 바이트·타이밍이 그대로다.
산식은 `src/battle/animationTiming.ts` 한 곳: `battleAnimationFrameStartUnits`(프레임 시작까지의 기본 프레임 수), `battleAnimationFrameAtUnits`(흐른 칸 → 프레임).
길이·후속 길이·착탄 ms(`battleAnimationImpactMs`)·앞당겨 틀기(`battleAnimationLeadPlan`)·후속 시작·재생 루프(`battleAnimationDom.ts`)와 자료집 미리보기가 이것을 쓴다.
맵 `showAnimation`(`playSceneMapAnimations.ts`)과 이벤트 편집기 미리보기는 아직 hold 를 무시한다(프레임마다 같은 간격). 스토어 애니메이션 팩이 이 칸을 싣는다(`openwiki/asset-store.md`).

## 걷기 칩으로 서는 적 (2026-10-30)

- `EnemyRecord.walkChip?: { characterResourceId: string; characterIndex: number }`(0~7). 있으면 측면 전투에서 몬스터 그림 대신 걷기 칩(CharSet 288×256, 24×32)이 **오른쪽 보기** 행으로 선다. 없으면 기존 경로 그대로(바이트 동일). 정규화는 `normalizeEnemyWalkChip`(`databaseEnemyTroopRecordModel.ts`): 빈 id 는 버리고 칸은 반올림해 0~7 로 자른다. 변신(`transformResourceId`)한 적이나 id 가 풀리지 않는 칩은 옛 경로로 떨어진다.
- 그림: `battleFieldDom.enemyButton` 의 첫 분기가 `appendWalkChipBattler(..., "right")` 를 부르고(`facing` 인자, 기본 `"left"` 라 파티 경로 불변) 스프라이트에 `battle-enemy-image` 를 함께 단다 — 적 HP·표적·쓰러짐·맞춤 규칙이 계속 그림을 찾는다. 포즈는 파티원과 같다(대기·접근/복귀 걸음·공격 한 걸음·피격·쓰러짐).
- 준비 관문: `battleAssetPrefetch.troopImageUrls` 가 `walkChip.characterResourceId` 도 싣는다.
- 크기(2026-10-30): `EnemyRecord.battleScalePercent` 가 걷기 칩 적에도 먹는다. 예전에는 칸·노드 상자가 인라인 고정 px(48×64·96)라 200% 도 100% 와 같았다(실측: 두 적 모두 css 48×64).
  100% 가 아니면 `appendWalkChipBattler(..., "right", true)` 가 노드에 `--battle-walk-chip-k = --battle-enemy-scale × --battle-enemy-fit` 을 두고 노드 상자·칸·시트 크기·칸 위치(포즈·걸음 키프레임 포함)를 모두 그 배율로 calc 한다.
  노드는 발밑 가운데 기준이라 발이 그대로 서고(발 아래 여백 6px 는 배율과 무관), 상자가 함께 커져 조준 ▼·이름표가 가운데에 붙는다. 맞춤(`battleEnemyFit`)은 스프라이트의 `--battle-enemy-base-width/height`(=96px)로 잰다.
  100% 는 예전 인라인 값 그대로(파티 걷기 칩 경로도 불변). 실측(런타임 QA, retro2003 측면): 100% css 48×64 · 200% 94.4×125.9(fit 0.983) · 300% 128.4×171.3(fit 0.892), 200%·300% 의 발 바닥선은 같은 자리 100% 때와 같은 줄(화면 457.4px).
- 편집기: 적 탭 「걷기 칩 (서 있는 적)」 선택기. 조수: `upsert_enemy.enemy.walkChip {characterResourceId, characterIndex}`(고정 속성), 지우기는 `clearFields:["walkChip"]`. 풀리지 않는 id 는 `enemy-reference-not-found` 로 거부하고 후보 id 를 알린다(`tex_*_charset_*` 는 `<계열>-charset-*` 로 바꿔 받는다). 헤드리스 `simulate_battle` 은 그림과 무관해 영향이 없다.

## 상태 배지 글자는 저작 상태 이름 · 승리 띠·명령 질문은 용어 (2026-10-30)

한국어 측면 전투에서 마비 배지가 「PAR」, 승리 띠와 질문 줄은 고칠 수 없는 고정 글자였다.

- **상태 배지**: 글자는 원래 `03-vxace-status-nodes.css` 의 토큰별 `::before { content: "PAR" }` 였다(토큰은 `battleFieldDom.stateIconToken` 이 상태 id 로 고른다).
  이제 `statusIconCluster` 가 저작 상태 이름에서 `stateBadgeLabel`(`src/player/battleStatusLabel.ts`)로 짧은 글자를 뽑아 `data-status-label` 에 싣고,
  CSS `.battle-status-icon[data-status-label]::before { content: attr(data-status-label) }` 가 토큰 약어를 이긴다(명시도 0,2,1 > 0,1,1).
  규칙: 이름이 4글자 이하면 그대로(「마비」「독」), 한글·한자·가나가 든 긴 이름은 첫 낱말 3글자까지(「마비 상태」→「마비」), 긴 라틴 이름(「Paralysis」)은 비워서 CSS 약어(PAR)가 남는다.
  능력 증감(`*-up`/`*-down`, 화살표가 뜻)과 전투불능(`death`)은 이 규칙을 타지 않는다. 런타임은 i18n DOM 번역을 받지 않으므로(게임 글자는 저작물) 게임의 언어 = 저작한 상태 이름이다.
- **승리 띠** `meta.terms.battleVictory`(기본 「승리!」) — `battleDom.showFinaleStamp`. 에메랄드 화면에는 띠가 없다. 「전멸…」은 아직 고정 글자다.
  - **적 그룹별 덮어쓰기** `TroopRecord.victoryBanner?: string`(최대 40자, 2026-10-30). 우선순위는 이 전투 적 그룹의 `victoryBanner` → `terms.battleVictory` → 기본 「승리!」이고,
    빈 문자열은 어느 단계에서도 「없음」이다(`resolveVictoryBannerText`, `src/project/terms.ts`). `normalizeTroopRecord` 는 비거나 빈칸뿐이면 키를 만들지 않는다(옛 JSON 바이트 유지).
    편집: 적 그룹 「설정」 카드의 「승리 띠 글자」(자리표시자 = 지금 용어 값). 조수: `upsert_troop` 의 `troop.victoryBanner`(문자열; 빈 문자열 또는 `clearFields:["victoryBanner"]` = 지움).
- **명령 질문 줄** `meta.terms.battleCommandPrompt`(기본 「{name은} 무엇을 할까?」) — `battleDirectorDom.commandPromptState` 가 `formatBattleCommandPrompt`(`src/project/terms.ts`)로 채운다.
  `{name}` = 이름 그대로, `{name은}`·`{name이}`·`{name을}` = 받침에 맞춘 조사. 포켓몬 화면은 이름 자리표시자 바로 뒤 첫 빈칸이 줄바꿈이 된다 — 기본값에서 예전 글자와 한 글자도 다르지 않다.
- 편집: 자료집 「용어 → 전투」(명령 질문·승리 띠, 미리보기 포함). 조수: `set_project_settings` 의 `terms.battleVictory`·`terms.battleCommandPrompt`(문자열, 설명 달림 — 빈 문자열은 무시).
- 시험: `test/battleTermsAndStatusLabels.test.ts`.

## 기술 목록에 기본 공격(skill_attack)을 싣지 않는다 (2026-10-29)

`battleCommandDom.ts` `listedSkillIds` 는 사람 배우의 기술 목록에서 `skill_attack`(이름 「공격」)을 뺀다 — 「공격」 명령과 같은 것이다.
실어 두면 「스킬」을 열자마자 첫 줄이 「공격」이라 「카일의 공격!」 이 나갔다(잊힌 지하묘지·마왕의 동굴). 몬스터 파티(포켓몬 「싸운다」 4칸)는 그대로다.

## 레트로 파티 창 수치 칸은 글자만큼 늘어난다 (2026-10-29)

`_retro2003.css` 파티 창 줄의 HP·MP 칸은 `minmax(92px, max-content)` · `minmax(56px, max-content)` 이다. 92px 고정이면
네 자리 최대 HP(「1447/1447」, 마왕의 동굴 실측)가 「1447/14」 로 MP 칸 밑에 잘렸다. 늘어난 폭은 이름 칸(`minmax(0,1fr)`, 말줄임)이 내준다.
실물 게임 전투 QA 는 `qa:runtime --whole-game` (`openwiki/testing.md`).

게임 오버(`gameOver.css`): 배경 그림이 깔리면 본문·선택지에 글 폭만큼 어두운 판(`rgb(8 8 9 / .74)`)을 깐다 — 그림 속 인물 위로
본문이 그대로 지나가 읽히지 않았다(잊힌 지하묘지). 「PgUp/PgDn 본문」 안내는 본문이 1px 넘게 넘칠 때만 붙는다(한 줄도 반올림으로 붙던 것). 선택지 판들은 가장 긴 글 폭 하나로 맞춰 한 덩어리로 놓는다(글 길이마다 폭이 달라 계단처럼 어긋났다 — 폐병원, 증거 `horror-gameover-{before,after}.png`).

## 피해 계열 받는 피해 %(물리·마법) · 상태가 바꿔 쓰는 값 · 「적이 상태에 걸렸다」 전투 조건 (2026-10-24)

`EnemyRecord.damageTypeRates`(선택, `{ physical?, magic? }` 정수 %, 0~1000, 비면 저장 안 함)는 적이 **피해 계열별로** 받는 피해 배율이다.
계열은 기술의 `effect.statistic` 으로 가른다 — `mind`(마력 계열) = magic, 그 밖(공격력 계열·통상 공격) = physical. 속성과는 따로다
(빛 속성이어도 공격력 계열이면 물리). 0 = 무효, 300 = 세 배.
`StateRuntimeEffects.damageTypeRates`(같은 모양)는 그 상태인 동안 기본값을 **바꿔 쓴다**(곱하지 않는다). 여러 상태가 같은 계열을 정하면 가장 큰 값.
그래서 「마법 무효(magic 0)인 적」도 상태 하나(magic 300)로 그 동안만 마법 ×3 이 된다(폴른 스타 1막 용 · 「관통상」).
곱은 `battleElementModifiers.damageTypeMultiplier` 한 곳, `runtime.ts` 의 통상 공격(아군·적)·기술 피해 hitMultiplier 와
효과 꼬리표(effectiveness: 0 → 「무효」, >1 → 「약점!」)에 같이 곱한다. 회복에는 안 곱한다. gen1 경로는 그대로.

트룹 전투 이벤트 조건 `{ kind: "enemyState", enemyId?, stateId, present? }` — 살아 있는 적(생략 = 아무 적)이 그 상태에 걸려 있으면 참
(`present: false` 면 걸려 있지 않을 때 참). 매 행동 뒤 평가하므로 `span: "moment"` + `runOnce: false` 와 스위치 하나로
「걸린 순간 한 줄」「풀린 순간 한 줄」을 띄운다(같은 스위치를 켜고 끄며 번갈아). 편집기 트룹 조건 폼에는 아직 전용 칸이 없다(잠긴 종류로 보인다).

## 장비 「주는 피해 ±%」·「받는 피해 ±%」 (2026-10-24)

`EquipmentRecord.damageDealtPercent` / `damageTakenPercent`(선택, 정수 -90~300, 0 이면 저장 안 함). 장착한 장비마다 더해
`EquipmentRuntimeEffects` 에 실린다(`battleBattlers.ts`). 곱은 `runtime.ts` 의 `gimmickDamageMultiplier` 한 곳 —
통상 공격(아군·적)·기술 피해(물리·마법) 모두 이 곱을 지난다. 배율 하한 0.1. 적은 장비가 없어 영향 없음. 회복에는 안 곱한다.
편집기 장비 폼 「주는 피해(±%)」「받는 피해(±%)」, 효과 요약·상점 비교 표에 나온다. 헤드리스 확인: 전 장비 +30% → 늑대전 평균 5.5→2.7 차례, 받는 -50% → 남은 HP 911→1038.

## 광역기 한 번에 맞기 · 숫자 꼬리표 · 무기 보너스 · 상태 상한 · 장비 드롭 (2026-10-24, fs-battle)

**광역기 묶음 (`src/player/battleSequencer.ts`).** 한 행동(`actionId`·쪽·사용자·명령·기술이 같고 `aside` 없는 damage/healing/miss)이
서로 다른 대상 둘 이상을 치면 `collectTargetGroup` 이 한 묶음으로 잡는다. 같은 actionId 의 stateAdded/stateRemoved 도 함께 들어온다.
`playTargetGroup` 은 머리 항목 애니메이션을 **한 번** 틀고, 접근 박자 뒤 한 타이밍에 모든 대상의 숫자·HP·번쩍임을 같은 작업에서 올린다
(`BATTLE_GROUP_IMPACT_STAGGER_MS = 0` — 30ms 타이머 간격은 부하에서 49~144ms 로 벌어져 차례로 맞는 것처럼 보였다).
메시지는 「적 N체에게 합계 X 피해! 약점을 찔렀다!」 한 줄, 쓰러짐은 「A, B, C을 쓰러뜨렸다!」 한 줄, 상태는 종류별 한 줄(`playGroupStates`).
`battleDom` 은 `onImpactGroup` 으로 맞는 대상 전체를 `hitTargetIds` 로 표시하고 히트스톱 해제 때 모두 깜빡인다.
**단일 대상 경로는 그대로다** — `planEntryBeats` 로 뽑아낸 같은 박자를 쓴다. 에메랄드 문장 경로(`emeraldNarrationActive`)는 묶지 않는다.

**광역 보조기 묶음 (2026-10-30, 이세계 고딩 리뷰).** 파티 전체 버프처럼 피해 0 보조 기술(「action」 항목)은 런타임이 대상마다
`[action, stateAdded…]` 를 적어서, 대상마다 「…을 사용했다!」·시전 동작·상태 문장이 따로 돌았다(넷 버프 약 4.2초).
`collectSupportGroup` 이 같은 행동(actionId·쪽·사용자·명령·기술, 피해 0·명중)의 action 이 서로 다른 대상 둘 이상이면 그 사이의 상태 부여·해제까지 한 묶음으로 잡고,
`playSupportGroup` 이 선언 한 줄·시전 박자 한 번 → `playGroupStates` 로 같은 상태끼리 한 줄(「강민재, 에델, 피오의 공격이 올랐다!」, 대상 위 글자는 함께) →
아무것도 안 붙은 대상만 끝에 한 줄(「…은 이미 공격 상승 상태다.」/「…에게는 효과가 없었다.」)로 돈다. 특수 결과(special)·피해가 끼면 묶음을 거기서 끊는다.
보조기 밖에서도 같은 행동의 같은 상태 부여·해제가 서로 다른 대상에 연달아 오면(`collectStateRun`, 쓰러진 대상의 해제는 건너뜀) 한 줄로 묶는다 — 승리 직후 「강민재, 에델, 피오, 꾸르의 공격 상승이 풀렸다.」가 대상마다 네 줄로 돌던 것.

**숫자 꼬리표 (`battleFieldDom.showDamageFeedback`).** 팝업 앞에 `.battle-damage-popup-tag` — 치명타! · 약점! · 저항 · 무효 · 무기↑.
`data-effectiveness` 로 약점(주황)·저항 색. 레트로 스킨 덮어쓰기는 `27-retro-motion.css`.

**무기 보너스 `SkillRecord.weaponAffinity { elementIds?, bonusPercent }`.** 사용자의 장비 `attackElementIds` 에 그 속성이 있으면 피해 ×(1+bonus/100).
`elementIds` 가 비면 기술 자신의 `elementId`. 결과·타임라인에 `weaponAffinity: true` → 「무기↑」 꼬리표. 정규화 1~300%, 속성 8개까지.

**상태 상한 `StateRuntimeEffects.maxTurns` (0~9).** 자연 회복 굴림과 별개로 그 차례 수가 차면 반드시 풀린다(보스 수면·정지 무한 사슬 방지).

**장비 드롭.** `rewards.drops[].itemId` 에 장비 id 를 써도 된다 — `combatReferences` 가 장비도 받고, 결과 창 이름은 장비 이름으로 찾는다.
소지품은 `session.inventory` 하나라 그대로 들어간다(보스 고유 무기). 편집기 드롭 칸 선택기는 아직 아이템만 보여 준다.

**QA.** `scripts/lib/runtimeQaBattle.mjs` 의 `battle` op 가 전투 DOM 을 계획대로 누른다(`plan` 배우별 큐, `명령@대상`, 막힌 칸은 fallback,
`logPath` 에 팝업·문장 시각 JSONL). 폴른 스타 체크포인트 `checkpoints/fallen-battle.json` + 픽스처 `scripts/qa/runtime/fallen-battle-fixture.mjs`.

**맞아서 깸의 기록 순서 (`runtime.ts` `pendingHitWakes`).** 피격 해제(수면 등 `recoverWhenHitChance`)는 피해 판정 직후 일어나지만
타임라인에는 그 타격 엔트리 **뒤**에 넣는다. 같은 대상의 damage/miss 는 지나 보내고, 다른 기록·다음 명령·스냅숏·라운드 로그에서 내보낸다.
같은 대상의 damage/miss 바로 뒤에 붙고(애니메이션은 `attachAnimationToLatestTimeline` 이 그 타격에 단다), 그 타격으로 쓰러졌으면 기록하지 않는다.
광역기로 쓰러진 대상의 상태 변화(걸림→죽어서 풀림)는 묶음 상태 줄에서 말하지 않고, 쓰러져 남은 대상의 stateRemoved(전투 끝 정리 등)는
시퀀서가 건너뛴다(`staysDown` — 뒤에 그 대상의 damage/healing 이 없을 때만).
QA battle op 는 전투 중 대사(.dialogue-box)를 1.6초, 결과 창 쪽마다 2.2초 두고 넘긴다(영상에서 읽히게).

## 전투 진입 그림 준비 관문 battle readiness gate (2026-10-24)

원인: `playSceneBattle` 이 진입 연출 덮개 직후 전투를 얹고 그림을 기다리지 않고 열었다. `mountBattleScene` 은 소리만 미리 받았고
`battle*Dom` 은 `img.src`/CSS `background-image` 만 걸어 첫 프레임에 적 초상·배경이 비고, `--battle-sprite-top-pad` 는 열린 뒤 비동기 프로브로 정해졌다.
느린 망에서는 장면 겹 PNG 같은 저우선 요청이 wav·이펙트 그림·BGM 홍수 뒤에 줄을 서서 더 늦었다.

- `src/player/battleReadiness.ts` — `whenBattleStageReady(root, {extraUrls, settle, timeoutMs})`. 무대 안 `img`·배경 URL 을 모아 디코딩하고(절대 href 키 캐시, 지도 선로딩과 공유), 상한 `BATTLE_READY_TIMEOUT_MS`=6초를 넘기면 `[battle-ready]` 경고 후 그대로 연다.
  무대 그림은 필수, 첫 전투 연출 시트(`battleAnimationSheetUrls`)는 무대가 끝난 뒤 요청하고 `BATTLE_EXTRA_GRACE_MS`=800ms 만 더 기다리며, 장면 겹(`battleScenery`)은 `BATTLE_SCENERY_GRACE_MS`=1500ms. 요청은 `fetchPriority="high"`.
- `mountBattleScene({deferStart:true})` → `controller.ready: Promise<void>` 와 `begin()`. `playSceneBattle` 은 `ready` 를 기다린 뒤 `markBattleEntry; begin(); entryTransition.reveal()`.
- `settle` 콜백에서 `--battle-sprite-top-pad` 를 이미 디코딩된 그림 크기로 첫 페인트 전에 계산한다(`settleBattleTopPads`).
- 대량 워밍업(`retroSkillChoreography` 이펙트 시트, 전투 소리 preload)은 `deferUntilBattleReady` 로 관문이 끝난 뒤(없으면 7초 뒤)로 미룬다 — 안 그러면 좁은 망에서 무대 그림의 대역을 먹는다.
- `src/player/battleAssetPrefetch.ts` — `loadMap` 끝에서 그 지도의 조우·이벤트 전투에 나올 수 있는 모든 troop 의 전투 그림과 공용 UI·배경을 idle 에 동시 2개로 데운다(중복 제거).
- 진입 연출이 없는 `quickBattleModal`·`testPlayModal`·`backBattlerHarness` 는 바꾸지 않았다.
- 실측(출하 플레이어 프로덕션 빌드, 1.5Mbps/300ms, 캐시 끔, 크로노벨 보스): 느린 망 첫 프레임 빠진 img 1·배경 7 → 0, 진입 +1.3초; 빠른 망 +0.5초. 재현 `node scripts/qa/runtime/battle-preload.record.mjs --out <dir> --static <빌드>`.

## 전투 체감 battle-feel r1 (#3063 머지) · r2 (2026-10-20)

사용자 「전투가 허접」. 출하 player 녹화(`scripts/qa/runtime/battle-feel.record.mjs --out <dir> [--res 640x360] [--only group,boss,defeat]`,
demo-v3 녹화 사본 + 일반 무리·보스·전멸 적 그룹)로 전/후를 비교했다. 바꾼 것:
- **넓은 무대**: 도트 측면(`data-battle-motion="retro"`)은 host 비율을 따라 논리 폭 640~854(`calculateBattleStageWidth`, `--battle-stage-width`, `data-battle-stage-wide`).
  16:9 새 프로젝트에서 4:3 무대 좌우의 남색 띠가 없어진다. 겹 배경은 넓을 때 cover·아래 정렬(가로 늘림 없음).
- **번쩍임**: 맞은 몸은 흰 덩어리 대신 밝기(2.1), 점멸은 반투명 대신 밝기. 스펠 화면 막(`retro-skill-screen-flash`·`retro-class-veil-flash`·`battle-screen-flash`)은 2프레임 끊김, 통상 명중의 무대 흰 막은 끔, 아군 피격 붉은 테는 0.42.
- **피해 숫자**: 32px 굵은 8방향 테두리, 도트 측면은 빼기표 없음.
- **말수**: 게이지 대기 문장 없음(빈 윗창은 숨김), 자동 전투 통상 공격도 「X의 공격!」, 단축키 안내는 바뀐 순간 1.6초만.
- **시전 모으기**: 시전 approach 비트 동안 발밑 고리·빛기둥(시전 종류 색) — CSS 만.
CSS 는 전부 `29-impact-contact.css` 끝(+ `26-battle-scenery.css` 넓은 무대 절). 전/후 페이지 `~/claude-viz/battle-feel-1.html`.

r2(도트 측면만):
- **정수 도트 배율**: 무대 배율 s 에서 자산 1px = 2·s 게임 px(640×360 → 1.5, 480×270 → 1.125)라 선이 번졌다.
  `calculateBattleAssetZoom` 이 `.battle-field` 에 `zoom = round(2s)/(2s)`(`--battle-asset-zoom`, `data-battle-asset-scale`)를 건다 —
  640×360 은 2px(1.333배), 480×270 은 1px(0.889배), 320×240·전투 테스트 모달은 그대로. 배틀러·연출 칸·피해 숫자가 함께 바뀌고,
  걸음·연출 위치는 원래 각 요소의 rect/offsetWidth 로 재므로 그대로 맞는다. px 무대 위 여백은 `--battle-stage-inset-top` 선언(01) 에서 zoom 으로 되나눈다.
  피해 숫자의 배너 여유(64)는 레이어 배율로 화면 px 로 옮긴다(`battleFieldDom`) — 큰 적 머리 위 숫자가 배너 뒤로 잘렸다.
- **보스**: `data-collapse="bossSink"` 적이 있으면 인트로 2초(`introHoldMs` 훅, `BATTLE_BOSS_INTRO_MS`) 동안 검은 실루엣 → 내려앉아 땅울림 → 흰 번쩍 → 색,
  아래 레터박스 띠, 살아 있는 동안 무대 가장자리 붉은 어둠. 녹화기는 확인키를 한 번만 누른다(연타하면 인트로가 SKIP_SPEED 로 지나간다).
- **결과**: 도트 결과 판은 반투명 막, 가운데 줄을 비워(`grid-template-areas` 에 `". ."`) 이긴 파티가 보이고 창 넷이 차례로 내려앉는다. 전멸은 무대가 잿빛으로 식은 뒤 창이 떠오른다.
- **죽은 시간**: 메뉴가 닫힌 게이지 충전 구간은 틱을 3배로 감고(`BATTLE_IDLE_CHARGE_BOOST`), 연출이 끝나면 다음 틱을 바로 돈다(`battleTick`). 행동 순서는 그대로.

r3:
- **진형 간격**: 진형 자리는 고정 오프셋이라 그림이 커지면 앞뒤 적이 겹쳤다. `syncEnemyGroup` → `spreadRetroEnemyRow` 가 각 적 그림의 레이아웃 크기 ×
  대기 포즈 불투명 범위(`battleContactBounds(url,"idle")`, 등록 안 된 그림은 칸 전체)로 저작 단위 상자를 만들고, `battlerPlacements.spreadEnemyFormation` 이
  세로로 겹치는 두 상자의 가로 겹침을 좁은 쪽 폭 12% 이하로 좌우로 벌린 뒤 무게중심을 되돌린다(상자 x 8~206, 아군 222 앞). 결과는 그룹 크기·적 id 키로 `group.dataset.formation` 에 둔다.
  옮겨진 적(moved)이 있거나 필드 위 전투면 건너뛴다.
- **승리 화면**: 도트 결과 판을 왼쪽 58% 기둥으로 — 오른쪽 아군 승리 포즈가 가리지 않는다.

## 포획 연출 · 도감 등록 문장 (2026-10-16, poke-sys ⑦)

- 시각 QA: `MODE=success|fail|both [SHAKES=0..3] [VIDEO=1] unshare -rn sh -c "ip link set lo up && node scripts/qa/runtime/monster-capture.scenario.mjs <campaign.json> <outDir>"` — 실제 가방 버튼으로 볼을 던져 프레임 연속 캡처(+녹화)·전투 문장 로그(`<mode>MsgLog`)를 남긴다. 진단 전용.
- 연출(`battleFieldDom.playCaptureCinematic`): 포켓몬 스킨 일반 전투(온필드 제외)는 **주인공 뒷모습(번들 `battle-trainers/<troop.trainerSprite.back|hero_m>/back.png`, 새 그림 없음)이 내 몬스터 자리에 서서 손을 휘두르고**, 구슬이 그 손에서 떠난다(몬스터는 그동안 `.battle-capture-thrower-active` 로 투명). 구슬은 상대 몸통(그림 상자 하단 0.84) 위에 앉는다 — 예전 발끝 좌표는 아군 HUD 에 절반이 가렸다. 흡수 때 흰 섬광, 흔들림 ±30°·±12px, 잡힘은 금빛 별 6개+밝은 구슬, 탈출은 붉은 섬광+몬스터가 튀어나옴(`battle-capture-escaped`). 효과음: 던지기·흔들림·잡힘·탈출은 monster-sfx 세트(`playMonsterSfxNow`), 도감 등록 징글만 `battleSfx` "dex"(합성).
- 시퀀서: 연출은 실시간이라 행동 비트(무게 배율·템포·배속으로 줄어듦)에 맞춰 늘려 넘긴다(`cinematicBeatMs`, `approachScaleFor`) — 안 그러면 「잡았다!」가 구슬이 흔들리는 도중에 떴다. 결과 문장은 최소 `CAPTURE_RESULT_HOLD_MS`(1300ms) 체류.
- 도감 등록: 캠페인 도감(`system.monsterCampaign.speciesIds`)에 있는 종을 처음 잡으면 `lastCaptureResult.newDexEntry` + 타임라인 special(`aside:"dex"`) 한 줄「{name}의 데이터가 도감에 등록되었다!」+징글. 문구는 **선택 필드** `monsterCampaign.dexRegisteredText`({name}=종 이름, ≤80자)로 바꾼다 — 조수 `configure_monster_campaign definition.dexRegisteredText`, 별칭 「도감 등록 문장」. 도감 영수증(mx_caught_)은 여전히 승리·도주 커밋 때만 찍힌다(패배로 버려지는 포획은 도감에 안 남는다).
- 실패 문구: 흔들림 0~3회별 4행 × (에메랄드 고정 / 그 밖 스킨 변형 2개를 굴림 값으로 번갈아)(`battleDirectorDom.captureFailLine`).
- 단위 `test/captureDexRegistration.test.ts`(미실행). `monster-journey.mjs` 가 던지는 주인공·구슬·흔들림·잡힘/탈출·도감 문장을 단언(`capture-cinematic`, `capture-dex-line`).

> 저장소 전환 안내(2026-09-21): 아래 옛 원격 DB·설정·명령은 과거 기록이다. 현재 저장·이관 지침은 [프로젝트 저장 전환](storage-retirement.md)과 AGENTS를 따른다.

## 조건부 볼 · 포획 볼 기록 — 포켓몬식 그물·퀵·타이머·리피트 볼 (2026-10-16, poke-depth PR6)

- 데이터: `ItemCaptureProfile.condition?: {kind: "type"|"firstTurn"|"turns"|"repeat", multiplier, types?, step?}`(**선택 필드**, 생략=조건 없음·저장 바이트 불변; multiplier 1.1~8). 기존 `ballClass`(poke/great/ultra/master)와 **겹친다** — 조건이 맞으면 포획 확률이 더 오른다. 규칙·정규화는 `src/battle/captureBalls.ts`(`normalizeCaptureCondition` 은 필수 매개변수가 빠지면 조건을 버린다).
- 종류: `type`(대상 타입이 `types` 중 하나면 ×multiplier — 그물 볼) · `firstTurn`(전투 첫 라운드에만, `turn===0` — 퀵 볼) · `turns`(`1 + 끝난 라운드×step`, 상한 multiplier — 타이머 볼) · `repeat`(대상 종이 도감에 이미 있을 때 — 전투가 시드한 `mx_caught_<종>` 스위치 — 리피트 볼).
- 적용(`runtime.ts applyCapture`): `captureConditionMultiplier` 를 gen1 은 `catchRate = min(255, 종 포획률×255×배율)` 에, 기본 모델은 `captureItemMultiplier×배율` 에 곱한다. 마스터 등급은 어차피 확정이다. 조건이 맞으면 전투 문장 하나(「신속 구슬이 첫 차례라서 힘을 발휘한다!」)가 던지기 줄 뒤에 나온다.
- 포획 볼 기록: `MonsterInstance.caughtBallId?`(선택, 세이브 검증 포함)를 포획 결과(`battleRewardsToSession`)가 채운다. 선물·시작 몬스터는 없음. 상태 메뉴 몬스터 상세에 「포획 볼 ◓ 이름」 줄(testid `status-menu-monster-ball-<id>`, 설명 = 등급·조건, 아이콘은 그 볼 아이템의 `iconResourceId`).
- 화면: 전투 포획 목록의 상세 칸이 조건 요약(「첫 차례 ×5」·「물·벌레 타입 ×3.5」)을 보인다(`battleCommandDom.captureItems`). 아이템 정보 화면의 「효과」 칸에 `조건 …`.
- 조수: `upsert_item.item.captureProfile.condition`(enum·숫자·타입 id 배열만, 자유 키 없음). 모르는 종류·kind=type 인데 types 없음·상성표에 없는 타입은 허용 값을 담아 `invalid-capture-condition` 로 거절. 레시피 `monster-capture-balls`.
- 예제 몬스터 원정: 그물·신속·경과·재회 구슬(`mx_ball_*`, `roster.ts EXPEDITION_BALL_IDS`)을 DB·상점에 추가. **그림 필요**: 네 볼은 기본 포획 구슬 그림(`cc0-jetrel-capture-orb`)을 재사용한다 — 볼마다 다른 도트 그림은 3/4 관문(object-gate)을 통과해야 하므로 만들지 않았다.
- 검증: `bun scripts/qa/poke-depth/balls.probe.mts`(엔진 4항목), `scripts/qa/runtime/poke-depth-balls.capture.mjs`(출하 플레이어 — 신속 구슬을 던져 잡고 상세에서 「포획 볼」 확인; LEGACY=1 이 「전」). 단위 `test/captureBalls.test.ts`(미실행).
- 남은 것: 레벨·HP·상태·시간대 조건(다이브·네스트·듀스크 볼), 볼 종류별 도감 필터, 볼별 던지기·흔들림 연출, DB 편집기 볼 조건 칸, 볼마다 다른 그림. 도감 아이콘은 기존 `monsterMenuIconResourceId` 그대로.

## 야생 조우 보호 — 도망 무적 걸음·벌레퇴치·탈출 로프 (2026-10-16, poke-sys ②)

- 도망 성공 → `grantEscapeGrace`(`playSceneMovement`), 걸음마다 `tickEncounterGuard`(`project/encounterGuard.ts`)가 면제를 깎는다. 세션 필드 `encounterGuard` 하나(저장·불러오기 왕복, 비면 생략). 벌레퇴치 `ItemRecord.repelSteps/repelBelowLead`, 탈출 로프 `escapeTo`(던전 `mapRole` 에서만). 자세한 규칙·조수 경로·화면 증거는 `openwiki/monster-expedition.md` 「야생 조우 보호·필드 도구·낚시」.

- **연막탄(탈출 스킬)** `SkillRecord.type==='escape'`(아이템의 `useSkillId`)는 `applySkillCast` 에서 도망 판정을 거쳐 성공이면 「연기에 몸을 숨기고 무사히 도망쳤다!」, 아니면 「이 싸움에서는 도망칠 수 없다!」(보스전). 아군만 쓴다. 폴른 스타 `skill_fs_smoke_pellet`(`flagship/fallen/battleItems.ts`).

## 지닌 도구(held item) — 아이템 선언 + 몬스터 개체가 하나 지님 (2026-10-16, poke-depth PR4)

- 데이터: `ItemRecord.heldEffect?: {kind, thresholdPercent?, healPercent?, healFlat?, status?, type?, percent?}`(**선택 필드**, 생략=지닐 수 없는 아이템·저장 바이트 불변)와 `MonsterInstance.heldItemId?`(선택, 세이브 슬롯 검증 `isMonsterInstancesRecord`). 종류 다섯 enum — `healBelow`(HP 가 문턱 이하가 되면 먹고 회복, 1회용)·`cureStatus`(주요 상태가 걸리면 먹고 치료, 1회용)·`boostType`(같은 타입 기술 피해 percent 101~200)·`endureOnce`(가득 찬 HP 에서 쓰러질 피해를 HP 1 로 버팀, 1회용)·`regen`(매 차례 말 최대 HP 의 percent 1~25 회복, 안 사라짐). 순수 규칙·정규화는 `src/battle/heldItems.ts`(`normalizeHeldItemEffect` 는 필수 매개변수가 빠지면 효과를 버린다).
- 적용 범위: **gen1 전투 모델의 파티 몬스터만**(적에게는 `heldItemId` 가 없다). `monsterPartyBattlers` 가 인스턴스의 `heldItemId` 를 배틀러에 싣고 `battlerSnapshot` 이 내보낸다.
- 훅 순서(`runtime.ts`): ① `applyExactGen1Damage` 에서 피해 배율(`heldBoostPercent`) → 버티기(`heldEndureDamage`, 가득 찬 HP 에서 쓰러질 피해면 `hpBefore-1`, 도구 소모, 문장은 `heldNotes`) ② 기술 하나가 끝난 뒤 `flushHeldNotes` + `triggerHeldItem`(맞은 쪽 → 쓴 쪽 순; 열매 회복은 `healing aside:"drain"` 엔트리, 상태 치료는 `stateRemoved reason:"effect"`) ③ 차례 말 잔여 피해 뒤 `applyHeldRegen` + `triggerHeldItem`. 소모된 도구는 `battler.heldItemId` 를 지운다.
- 전투가 끝나면: 열매·띠 같은 소모품은 **인스턴스에서도 지운다**(`battleRewardsToSession.applyBattleMonsterVitalsToSession` 이 `heldItemId` 를 되쓴다 — 쓰고 사라진 도구가 다음 전투에 되돌아오지 않는다).
- 필드: 메뉴 「가방」 → 도구 → 「지니게 하기」(원정 스타일은 행동 화면, 기본 스타일은 바로 대상) → 파티 몬스터. 이미 다른 도구를 지닌 몬스터는 바꿔 쥐고 옛 도구는 가방으로 돌아온다(`project/monsterHeldItems.giveHeldItem`, 인벤토리는 `itemTransitions` 정본). 몬스터 상세의 「지닌 도구」 줄을 고르면 가방으로 되돌린다(`takeHeldItem`, `onTakeHeldItem` 액션이 `onMoveMonster` 와 같은 길로 흐른다).
- 화면: 전투 상태 클러스터에 `◆` 알약(`.battle-held-pill`, testid `battle-held-<battlerId>`, 이름은 title·aria-label; 소모되면 사라짐)과 도구가 발동할 때의 전투 문장. 도구 정보 화면의 「효과」 칸은 `지닌 도구 · <종류>`.
- 조수: `upsert_item.item.heldEffect`(enum·정수만, 자유 키 없음). 필수 매개변수 누락·모르는 값·상성표에 없는 type 은 허용 값을 담아 `invalid-held-effect` 로 거절, gen1 이 아닌 프로젝트는 저장하되 경고. 레시피 `monster-held-items`.
- 예제 몬스터 원정: 회복 열매·불꽃 숯·끈기 띠·남은 먹이(`mx_held_*`, `roster.ts` `EXPEDITION_HELD_ITEM_IDS`)를 DB 에 넣고 상점 목록에 올린다.
- 검증: `bun scripts/qa/poke-depth/held-items.probe.mts`(엔진 6항목), `scripts/qa/runtime/poke-depth-items.capture.mjs`(출하 플레이어 — 메뉴에서 쥐여 주고 전투에서 열매가 발동; LEGACY=1 이 「전」). 단위 `test/heldItems.test.ts`(미실행).
- 남은 것: 슬롯 하나(몬스터당 도구 하나), 적·트레이너 몬스터의 도구, 야생 몬스터가 떨구는 도구, 특성·날씨와 얽힌 도구, 교체 시 발동 도구, 전투 중 도구 교환은 없다. rm2k3 전투 모델은 지원하지 않는다.

## 특성(ability) — 종마다 선언형 효과 하나 (2026-10-16, poke-depth PR3)

- 데이터: `MonsterSpeciesRecord.ability?: {name, description?, kind, type?, status?, stat?, percent?, healPercent?}`(**선택 필드**, 생략=특성 없음·저장 바이트 불변). 종류는 일곱 enum — `immuneType`(타입 무효, `healPercent` 가 있으면 흡수 회복)·`resistType`(percent 0~99)·`boostLowHp`(HP ≤ 1/3 에서 같은 타입 기술 percent 101~400)·`immuneStatus`·`contactStatus`(물리 피해를 받으면 percent% 확률로 공격자에게 주요 상태)·`statMultiplier`(attack=물리 공격, defense=물리 방어, mind=특수 공격·방어, percent 25~400)·`endure`. 정본·정규화·순수 효과 함수는 `src/battle/abilities.ts`(`normalizeMonsterAbility` 는 종류별 필수 매개변수가 빠지면 특성을 버린다).
- 적용 범위: **gen1 전투 모델의 피해 경로만**(`applyExactGen1Damage`). 다른 모델은 필드가 있어도 무시한다. 배틀러의 특성은 `abilityOfBattler`(종 id 또는 적 레코드의 speciesId)로 찾는다 — 플레이어 몬스터·야생·트레이너 몬스터가 같다.
- 훅 순서(`runtime.ts`): ① 타입 무효·흡수(기술이 닿기 전, 난수 바이트 0, 결과는 「효과가 없는 것 같다…」 + 설명 줄 + 흡수 회복 `healing aside:"drain"`), ② 능력 배율(공격 쪽은 `offense`, 방어 쪽은 `defense` 두 값에 모두 곱함 — 급소의 「단계·상태 무시」 계약과 같은 쪽에 들어간다), ③ 결과 피해에 위기 강화×타입 반감, ④ `endure`(가득 찬 HP 에서 쓰러질 피해면 HP 1 이 남게), ⑤ 접촉 상태(`applyContactAbility`: `gen1EffectChanceSucceeds` 확률, 공격자가 이미 주요 상태면 안 건다), ⑥ 상태 면역(`applyGen1States` — 확률 판정을 통과한 뒤 「○○은 특성 ○○ 덕분에 ○○ 상태에 걸리지 않는다!」). 설명 줄은 `abilityNotes` 에 쌓였다가 `flushAbilityNotes` 가 기술 결과 엔트리 **뒤에** `special` 로 기록한다.
- 예측(`battlePredict`)도 같은 순수 함수를 쓴다(타입 무효면 0, 배율·위기 강화·반감).
- 화면: 별도 알약 없음 — 전투 문장으로만 나온다. 상태 메뉴 「몬스터 → 상세」에 「특성」 줄(이름 + 효과 설명, testid `status-menu-monster-ability`). DB 편집기 종족 → 성장 탭의 「특성」 카드(`db-monster-species-ability-card`: 종류를 고르면 그 종류에 필요한 칸만).
- 조수: `define_monster_species.species.ability`(enum·정수만, 자유 키 없음). 필수 매개변수 누락·모르는 값·상성표에 없는 type 은 허용 값을 담아 `invalid-species-ability` 로 거절, gen1 이 아닌 프로젝트는 저장하되 경고. 레시피 `monster-abilities`(`toolCapabilityIndex.ts`). 원작 특성 이름을 그대로 쓰지 말 것.
- 예제 몬스터 원정: 주 타입별 특성(`roster.ts` `ABILITY_BY_TYPE` — 비행=땅 무효, 전기=접촉 마비, 불·물·풀·벌레=위기 강화, 바위=버티기, 격투=공격 125%, 독·얼음·에스퍼=상태 면역, 땅=전기 무효).
- 검증: `bun scripts/qa/poke-depth/abilities.probe.mts`(엔진 8항목), `scripts/qa/runtime/poke-depth-abilities.capture.mjs`(출하 플레이어, MODE=immune|contact|endure, LEGACY=1 이 「전」). 단위 `test/monsterAbilities.test.ts`(미실행).
- 남은 것: **개체별 특성 선택**(한 종에 특성 둘·숨은 특성)은 없다 — 종당 하나. 등장 시·교체 시 발동하는 특성(위협·날씨 소환)·턴 말 특성(가속·재생)·날씨/지닌 도구와 얽힌 특성은 해당 시스템이 들어온 뒤 더한다. rm2k3 전투 모델은 지원하지 않는다.

## 맹독·혼란 — gen1 전투의 상태이상 보강 (2026-10-16, poke-depth PR2)

- 범위: **`battleModel: "gen1"` 프로젝트(몬스터 수집)만.** 다른 전투 모델에서는 같은 레코드가 일반 상태처럼만 돈다(`upsert_state` 가 경고).
- 맹독 = `StateRecord.gen1MajorStatus: "toxic"`(독·화상·수면·얼음·마비와 같은 주요 상태 슬롯, 서로 배타). 차례 말마다 `stateTurns[id]` 카운터가 1→15(`gen1NextToxicCounter`)로 올라 **최대 HP 1/16 × 카운터**를 깎는다(`applyGen1PostActionResidual({kind:"toxic",toxicCounter})`). 교체해서 빠지면 카운터 0(`resetVolatileStatesOnSwitchOut`). 독·강철 타입은 독과 같이 맹독에 안 걸린다(`gen1MajorStatusBlockedByType`). 불꽃 타입은 화상, 얼음 타입은 얼음에 걸리지 않는다 — 기술을 준 타입이 달라도, 타입이 없는 접촉 특성도(`gen1StatusMoveBlockedByTargetType`). 상태 기술이 그래서 막히면 「○○은 불꽃 타입이라 화상 상태에 걸리지 않는다!」. 이미 다른 주요 상태가 있어도 「이미 ○○ 상태다」로 바꾸지 않는다. 피해 기술의 부가 실패는 문장을 남기지 않는다. 필드 걸음 독(`applyGen1FieldPoisonStep`)·포획 보너스·상태 오라는 독과 같다. 일반 독은 그대로 고정 1/16. 그 잔여 피해(`applyGen1Residual`)는 기술·통상 공격 뒤뿐 아니라 도구·방어·실패한 도망·실패한 포획·공통 이벤트 뒤에도 적용된다(회복약으로 독을 넘기는 차례가 생기지 않게). 교체로 빠지거나 도망·포획에 성공한 차례에는 적용하지 않는다. rm2k3 에서는 `applyGen1Residual` 이 바로 반환한다.
- 혼란 = `StateRecord.volatileStatus: "confusion"`(**새 선택 필드**, 생략=옛 동작). 주요 상태와 겹쳐 걸리고(`readGen1MajorStatus` 는 이 필드가 있는 상태를 주요 상태로 안 읽는다), 걸릴 때 바이트 하나로 남는 행동 수 2~5(`gen1ConfusionTurns`, `stateTurns[id]` 에 저장)가 정해진다. `prepareGen1CombatAction` 이 주요 상태(수면·얼음·마비) 뒤에 `stepGen1ConfusionBeforeAction` 을 부른다: 카운터를 하나 줄여 0 이면 풀리고(`stateRemoved`, reason natural, 그 행동은 정상), 아니면 바이트 하나로 절반(<128)이 **위력 40 무속성 물리 자해**(`gen1ConfusionSelfDamage`: 급소·자속·난수 없음, 자기 공격·방어에 상태·단계 배율 적용, 최소 1)로 그 행동을 잃는다. 자해는 `stateUpkeep` 엔트리(`userRecordId`+문장 「○○은 혼란에 빠져 자신을 공격했다!」)로 기록되고, 시퀀서는 이를 「명령을 못 쓴 차례」로 읽는다(`commandIncapacitated`) — 안 그러면 적의 첫 엔트리가 아군 명령 대사로 읽힌다. 이미 혼란이면 다시 안 걸리고 바이트도 안 쓴다. 교체해서 빠지면 풀린다. 전투가 끝나면 `removeOnBattleEnd` 로 풀린다(상태 레코드에 `runtimeEffects:{removeOnBattleEnd:true}`).
- RNG: 맹독은 바이트를 안 쓴다(걸리는 순간의 확률 굴림만). 혼란은 걸릴 때 1바이트, 행동마다 1바이트(풀리는 행동은 0바이트). 이 상태를 안 쓰는 게임의 난수열은 그대로다.
- 화면: 배지 `TOX`(진보라)·`CNF`(분홍, `stateIconToken` 이 `confus`·`toxic` 를 읽는다 — 옛 코드는 `confuse` 만 읽어 `state_confusion` 이 점(●)으로 떨어졌다). 에메랄드 문장: 「○○은 맹독에 걸렸다!」「○○은 맹독의 피해를 입었다!」「○○은 혼란에 빠졌다!」「○○의 혼란이 풀렸다!」. 혼란 오라(`confuse-stars`)는 `state_confusion` id 에 이미 매핑돼 있어 머리 위에 별이 돈다.
- 예제 몬스터 원정(`monsterExpedition/roster.ts`·`scarloxyPokemonDemoGame.ts`): `state_toxic`·`state_confusion` 추가. 독 6단계 기술이 맹독, 에스퍼·고스트·페어리 4단계 기술이 20~30% 혼란, 물 6단계 정화가 맹독·혼란까지 씻는다.
- 조수: `upsert_state` 의 `gen1MajorStatus` enum 에 `toxic`, 새 `volatileStatus` enum(`confusion`). 모델이 gen1 이 아니면 경고. 레시피 `monster-status-conditions`(`toolCapabilityIndex.ts`).
- 검증: `bun scripts/qa/poke-depth/status.probe.mts`(엔진: 맹독 25→150, 혼란 2~5·자해 ≈1/3 라운드), `scripts/qa/runtime/poke-depth-status.capture.mjs`(출하 플레이어, MODE=toxic|confuse, LEGACY=1 이 「전」). 단위 `test/statusConditions.test.ts`(미실행).
- 남은 것: 나머지 휘발 상태(풀죽음·씨뿌리기·바인드)·상태 치료 도구(만병통치약이 혼란을 낫게 함)·rm2k3 모델의 혼란은 다루지 않는다. 모든 기술의 수면 확률·턴 수는 기존 그대로.

## 날씨 — 기술이 켜고 전투 한 번 동안 유지 (2026-10-16, poke-depth PR5)

- 데이터: `SkillRecord.weather?: {kind: "sun"|"rain"|"sandstorm"|"hail", turns?}`(**선택 필드**, 생략=날씨 없음·저장 바이트 불변; turns 3~8, 기본 5 는 저장하지 않는다). 규칙·정규화는 `src/battle/weather.ts`(`normalizeSkillWeather` 는 모르는 종류를 버린다). 전투 날씨는 런타임 지역 변수라 **저장하지 않는다**(`BattleSnapshot.weather` 로만 나간다).
- 적용 범위: **gen1 전투 모델만**. 맵·트루프에서 날씨를 거는 길은 아직 없다(기술만).
- 훅(`runtime.ts`): ① `applyGen1Skill` 이 날씨 기술이 닿은 뒤 `setBattleWeather` — 같은 날씨가 이미 있으면 「하지만 아무 일도 일어나지 않았다!」, 다르면 덮어쓰고 시작 문장 ② `applyExactGen1Damage` 의 피해에 `weatherDamagePercent`(쾌청: 불 150·물 50, 비: 물 150·불 50; 타입은 `gen1CanonicalTypeForId`) ③ 라운드 끝(`completeStrictRound`, gauge 흐름은 사이클 마감 `markGaugeActionCycle`)에 `tickBattleWeather`: 지속 문장 → 모래바람(바위·땅·강철 제외)·싸라기눈(얼음 제외)의 최대 HP 1/16(최소 1) 피해 → 남은 차례 −1 → 0 이면 종료 문장 → `resolveOutcome`(피해로 승패가 갈릴 수 있다).
- 타임라인: 날씨가 만든 엔트리는 `weatherKind` 를 달고(피해는 `stateUpkeep`+message, 문장은 `special`), 배지가 바뀌는 엔트리는 `weatherAfter`(그 뒤 날씨, null=끝)를 싣는다. 스냅샷의 `weather` 는 명령 즉시 해결돼 문장보다 먼저 바뀌므로 `battleDom.pendingWeatherView` 가 재생한 `weatherAfter` 까지만 반영해 배지를 문장에 맞춘다(stateView·stageView 와 같은 방식). 피해 문장·팝업은 시퀀서가 표시 이름·날씨 이름으로 다시 만든다. HP 를 깎는 `stateUpkeep`(독·화상·맹독·혼란 자해·모래바람·싸라기눈)도 격파 대사의 막타다 — 잔여 피해로 쓰러지면 그 엔트리 뒤에 「쓰러뜨렸다!」·「쓰러졌다!」가 나오고, 같은 타임라인의 앞선 비치명 타격이 막타로 오인되지 않는다. 선고 문장에 이미 「쓰러졌다」가 있으면 격파 대사를 겹치지 않는다.
- 화면: 전투장 오른쪽 위 배지 `.battle-weather-badge`(testid `battle-weather-badge`, 「☀ 쾌청 4」 — 글자+색 4종, 새 그림 없음)와 전투 문장.
- 조수: `upsert_skill.skill.weather`(enum·정수만, 자유 키 없음). 모르는 종류·turns 범위 밖·모르는 키는 허용 값을 담아 `invalid-skill-weather` 로 거절, gen1 이 아니면 경고. 레시피 `monster-weather`.
- 예제 몬스터 원정: 주 타입 불·물·바위·땅·얼음 계통이 Lv30 에 날씨 기술(햇살·소나기·모래바람·싸라기눈 부르기, `buildWeatherMoves`)을 배운다.
- 검증: `bun scripts/qa/poke-depth/weather.probe.mts`(엔진 7항목), `scripts/qa/runtime/poke-depth-weather.capture.mjs`(출하 플레이어, MODE=sun|sand, LEGACY=1 이 「전」). 단위 `test/battleWeather.test.ts`(미실행).
- 남은 것: 맵·트루프·이벤트로 거는 날씨(필드 날씨→전투 시작 날씨), 날씨를 켜는 특성, 날씨 의존 기술(번개·솔라빔 등), 날씨 연장 도구(지닌 도구), DB 편집기 기술 폼의 날씨 칸, 예측(`battlePredict`) 반영, 날씨 그림 효과(비·모래 입자)는 없다. rm2k3 모델은 지원하지 않는다.

## 사람 적 = 걷기 칩 전투 시트 (2026-10-20)

적 레코드의 `monsterResourceId` 에 아군과 같은 `charset-battler-*`(144×384, 48px 셀 3열×8행 24포즈)를 적으면 인간 보스가 필드 모습 그대로 전투에 선다.

- **그리기**: `battleFieldDom.enemyButton` 이 아군과 같은 `actorBattleImage`(.battle-actor-sprite, 인라인 96px 칸·배경 시트)를 만들고 `.battle-enemy-image` 도 단다 — HP·이름·조준·히트스톱·쓰러짐 규칙이 그대로 문다. 노드에 `data-charset-enemy` + `data-battler-extended` 를 달아 `applyBattlerPose` 의 확장 칸(EXTENDED_POSE_FRAME)·시전 시트 경로를 아군과 공유한다. 업로드 그림이 같은 id 를 덮으면 이 경로를 타지 않는다(통짜 그림).
- **크기·방향**: 스킨의 적 상자(56×64·104×128)는 따르지 않고 아군과 같은 96px 칸이다. 시트는 왼쪽을 보고 그렸으므로 적 진영(왼쪽)에서 `transform: scaleX(-1)` 로 뒤집는다(27-retro-motion.css 끝 절). `battleScalePercent` 는 그 칸 그림을 발밑 기준 `scale(var(--battle-enemy-scale))` 로 키운다(2026-10-21, 폴른 스타 보스 발렌 200%) — 칸 상자·맞춤(`battleEnemyFit`)·이름/HP 판 위치는 바뀌지 않는다. 상태 배지 높이는 대기 칸의 위쪽 빈 줄(`--battle-sprite-top-pad`)로 맞춘다.
- **도트 측면 동작**(`battleRetroMotion`): 근접이면 `retroEnemyReach`(사람 적은 몸 앞 34/48·발 44/48 거울 비율)로 대상 아군 앞까지 걷고(`retro-walk-up`, 이동량 양수) 걷기 → 젖힘 → 휘두름 → 착탄 `attack` → `retro-return` 으로 돌아간다. 근접이 아닌 적 기술은 반 걸음 나와 `castTypeForSkill` 시전 칸(cast 시트)을 쓴다. `retro-thrust` 의 찌르기 방향은 `--retro-face`(사람 적 -1). 맞으면 `retroDamage` → hit/guard_hit 칸을 히트스톱 동안 붙들고 `retroHitRelease` 가 푼다(`ownsRetroHurtFrame`), 빗나가면 evade, 격파면 dying → dead 칸 뒤 420ms 지연 줄무늬 소멸(저작 `collapseEffect` 가 있으면 그것).
- **적에게 안 쓰는 칸**: 승리(victory·victory_b, 적이 이기면 전투가 끝난다), 아이템(item), 방어(defend·guard_hit — 적 노드에는 방어 상태 `data-battler-defending` 을 싣지 않는다), 빈사 weak·front·revive(아군과 같은 이유로 안 씀). 직업 스킬 재생기의 좌우 반전(`retro-skill-flip`)은 아군 전용이다.
- **확인**: `scripts/qa/runtime/charset-enemy.scenario.mjs`(폴른 스타 v9 사본에서 발렌을 `charset-battler-actor1-4` 로, 대기·대상 선택·맞음·걷기·휘두름·쓰러짐 6장 + `.omo/charset-enemy/*.json` 수치). netns 안에서 `npm run qa:runtime -- --scenario charset-enemy`.

## 필드 적 접촉 전투 진형 (2026-10-14)

접촉 트리거(eventTouch·touch·playerTouch) 이벤트의 `battleProcessing` 은 `playCommandBattle` 의 `contactEventFormation` 으로
`symbolContactFormation`(선제/기습)을 따른다. 명령에 `formation` 이 있으면 그쪽이 이긴다. 도구·계약·한계는 [필드 적](field-enemy.md).

## 주인공 연출 5종 · 사용자 재반려 후 수정 (2026-10-05)

직전 `snes-study-redraw-20261005` 판도 사용자에게 반려됐다. 현재 공용 그림은
`hero_magic_rework.py`와 `flame_cels.py`·`crystal_cels.py`·`lightning_cels.py`·
`aether_cels.py`·`water_band_cels.py`의 원본을 중앙 `snes_study_redraw.py --install`로 패킹한다.
화염의 긴 갈래/찢김, 결정 조각의 면, 굵은 낙뢰/바닥 방전, 큰 빛의 팽창/갈라짐을 다시 찍었다.
배경은 128px 폭 물결 띠와 단색 바탕으로 바꿨다. PWA 이미지 캐시는 v11이다.

용권 본체는 **기존 `pixel-enemies/hydra-three.png` 첫 96px 셀 재사용**이다.
명시 팔레트 치환만 적용하고 (16,16)에 배치한 128px 셀을 1,400ms 유지한다.
머리 셋/감긴 꼬리의 기존 실루엣을 사용하며 새 용 원화·날개·공격 자세를 그린 것으로 보고하지 않는다.
기존 ID/효과 규칙/앞뒤 층/셀별 시간 처리는 유지하며 화염 노출 시간과 설명을 갱신했다.

재현/출처/반려 보존: `docs/experiments/hero-magic-rework-20261005/README.md`.
확인 범위: `verify-shots/hero-magic-rework-20261005/SUMMARY.md`.
마법 네 개와 히드라 연출의 실제 전투 표시 및 자료집 다섯 미리보기를 확인했다.
소환은 전사에게 공용 연출을 연결한 임시 사본이며 원래 무도가 파티 시작 문제 해결은 아니다.
녹화 하네스 `--browser-graphics default`는 Chromium 기본 인자를 사용하고 기존 기본값은 `software`다.
시작/동적 모듈 로드 실패 기록은 따로 남겼다. 성공한 다른 설정을 원인 규명으로 보고하지 않는다.
공용 코드/자산 변경이며 사용자 정본 SQLite는 수정하지 않았다.
사용자가 이 판의 반영·커밋·PR 머지를 승인했고 `review-decision.json`에 원본/PNG 해시를 묶었다.

## FF6 조사 후 주인공 연출 5종 재저작 · 직전 반려 판 기록 (2026-10-05)

`skill_mage_fireball`, `skill_mage_blizzard`, `skill_mage_chain_lightning`,
`skill_cleric_holy_smite`, `skill_monk_dragon_fist`의 기존 공용 프리셋을 새 직접 도트로 바꿨다.
원본은 `scripts/asset-gen/pixel-fx/snes_study_redraw.py`의 문자 행/명시 좌표이며,
완전한 격자는 `hand-authored/*.study.px.json`이다. 기존 `*.hand.json`은 첫 판의 역사다.
재현: `python3 scripts/asset-gen/pixel-fx/snes_study_redraw.py --install`.
10장/64칸 중 소환체는 128px 원화 한 장을 1,400ms 유지한다. 64칸을 모두 다른 그림으로 세지 않는다.
배경은 직접 찍은 32px 물결 타일을 명시한 위치에 반복 조립한 128px 두 칸이다.

화염 8칸은 상승/갈래/찢김/잔불, 빙결 8칸은 성장/균열/파편, 번개 7칸은 두 낙뢰/잔전류다.
홀리는 배경/뒤 구슬/앞 구슬/착탄을, 용권은 소환체/푸른 배경 파동/착탄을 따로 그린다.
용권은 실제 소환 개체 생성이 아닌 기존 필살기의 그림 연출이며 단일 적 피해 범위를 유지한다.
FF6의 원형으로 확장하는 바하무트 파동이나 입에서 출발하는 브레스까지 구현한 판은 아니다.

`RetroFxLayer`의 공용 메타데이터 `frameDurationsMs`, `plane`, `opacity`, `ambient`, `contactFrame`을
타임라인·플레이어·자료집 미리보기가 읽는다. 프로젝트 저장 스키마 필드를 추가하지 않는다.
`retroSkillCatalog.recordLayers`는 공용 시트의 메타데이터를 복제 연출에도 전달한다.
ambient 층은 표시 수명만 늘리고 명중/피해 접촉을 만들지 않는다. 새 착탄 소리는 contactFrame에 맞춘다.
캐릭터 손잡이의 기존 고정 간격 압축/종료 계산은 직접 정한 노출 시간을 보존한다.
뒤 구슬은 배틀러 뒤, 배경은 전장 뒤에서 고정 도트 크기로 반복한다. `*-f0/1.png`는 배경 전용 셀 사본이다.
PWA 자산 캐시 v10을 사용한다.

당시 근거/확인 범위: `docs/experiments/snes-study-redraw-20261005/README.md`,
`verify-shots/snes-study-redraw-20261005/SUMMARY.md`. 그림은 후속 평가로 반려됐다.
공용 코드/자산 변경이며 사용자 정본 SQLite는 수정하지 않았다.

## 주인공 마법 첫 판 및 공용 24종 철회 기록 (2026-10-05)

후속 공용 효과 24종과 소환 v2도 사용자에게 반려됐다. 새 24종의 기본 DB·공용 카탈로그·
기본 효과 대체 배선을 철회했다. 기본 `anim_px_*`는 기존 17종이며 `skill_fx_*` 예제를 자동 설치하지 않는다.
철회 당시 소환 PNG/생성 진입점은 작업 전 HEAD로 복원했다. 위의 후속 재저작이 현재 공용이다.
반려된 v1은 `docs/experiments/shared-hand-fx-20261005/rejected-summon/`,
v2와 24종의 PNG/원본/배선 사본은 같은 디렉터리의 `rejected-release/`에 보존한다.
일반 support 스킬의 대상 층이 지워지던 원인은 캐릭터 모션의 `preparing`이었다.
`buildPlan`의 준비 판정은 `battleGimmick`이 있는 support 준비 동작에만 적용한다.
일반 보호·반사·재생·봉인은 대상 층을 유지한다.
최신 재현/근거: `docs/experiments/shared-hand-fx-20261005/README.md`,
`verify-shots/shared-hand-fx-20261005/SUMMARY.md`.

직접 격자 저작은 [도트 저작 스킬](pixel-dot-authoring.md)을 따른다.
첫 판 `scripts/asset-gen/pixel-fx/hand-authored/`의 `*.hand.json` 4개가 픽셀 원본이며,
`hand_pixels.py`는 행과 명시된 좌표를 읽고 `*.px.json`으로 펼친다. 생성기 진입점도 이 원본을 읽는다.
첫 판의 `mage_fire_burst`(64×10), `mage_blizzard`(64×10), `mage_chain_bolt`(64×8)는
직접 격자 시트로 교체했다. 64px은 60ms다. 소환의 직접 격자 v1/v2는 모두 반려 기록이다.
소환의 보조 검토 GIF만 70ms로 양자화했다. 스킬·층·앵커 계약은 기존 공용 카탈로그를 사용한다.
파이어볼 투사체·블리자드 눈·용권의 별도 착탄 층은 기존 연결이다.

검토판과 재현 명령은 `docs/experiments/hand-magic-20261005/README.md`.
런타임 기록은 `verify-shots/hand-magic-20261005/SUMMARY.md`를 먼저 읽는다.
공용 코드/에셋 변경이며 사용자 프로젝트 SQLite 콘텐츠는 수정하지 않는다.

## 전체 몬스터 후속 재저작 · 140종 9포즈 (2026-10-03)

후속 소리 포함 전투 녹화는 `scripts/qa/runtime/monster-battle-av.mjs`다.
임시 fixture의 실제 키보드 전투를 독립 Xvfb + PipeWire/Pulse 모니터에서 같은 ffmpeg로 캡처한다.
게임 BGM·HTML 오디오·WebAudio 타격음을 실제 출력에서 녹음하고 H.264/AAC MP4로 저장한다.
`verify-shots/monster-battle-av/SUMMARY.md`를 먼저 읽고 표시된 프레임만 연다.
소스와 정본 프로젝트를 바꾸지 않는 녹화 경로다.

「다른 몬스터들도 전부」 요청에 따라 반려된 일괄 초안의 나머지 **135종**을 다시 저작했다.
긍정 평가를 받은 청록 히드라·갓파·회색 늑대·동굴 박쥐·해골 전사의 5종 PNG는 바이트까지 유지한다.
새 원본은 `scripts/asset-gen/pixel-enemy/redraw/{organic,arcane,humanoid,bosses}.py`와 세부 모듈이다.
현재 140종은 native64 126종·native96 14종, 총1,260칸이다. 새 그림은 이미지 생성 도구 없이
최종 격자의 좌표·명암 군집을 직접 저작하고 관절 좌표로 포즈를 그린다. 쓰러짐은 별도 그림이다.
유기체는 좌표별 클램프 없이 부위 전체를 부착점 기준으로 맞추고 선 두께까지 경계를 확인한다.

ID·공용 PNG 경로·이동 유형·대기 속도는 유지하고, 셀 크기를 시트 등록·자료집·접촉 경계에 함께 반영한다.
시트는3×3, 초상은 첫 칸과 동일하다. `scripts/asset-gen/pixel-enemy/refresh/registry.py`가 모든 옛 생성 진입점을 최신 원본으로 연결하며,
반려된 본체 소스는 `refresh/rejected-archive/`에만 보관한다. PWA 이미지 캐시는 v9다.
재생성은 `redraw/export.py <group>` 후 `redraw/integrate.py <group>`; 전체/종별 기존 명령도 같은 원본을 쓴다.
원본 재현·PNG·메타데이터 확인은 `scripts/asset-gen/pixel-enemy/redraw/inspect-native.py`, 공용 참조 확인은
`scripts/content/audit-monster-redraw-all.mts`다. 실제 전투는 `scripts/qa/runtime/monster-redraw-all.mjs`의
7개 이동 계열 fixture로 `player.html` + export shim을 통과한다. 140종 모두의 실제 행동 반복을 검증했다는 뜻은 아니다.
자세 강제 표시와 키보드 입력의 실제 프레임 관찰을 구별하며, 쓰러짐의 매 rAF 표시를 보장하지 않는다.
최신 근거는 `verify-shots/monster-redraw-all/SUMMARY.md`, `runtime/SUMMARY.md`; 저작 계약은
`tiledata/monster-redraw-all/README.md`다. 새135종의 사용자 그림 검토는 별도이며 정본 SQLite·외부 저장소를 수정하지 않는다.

## 갓파·늑대·박쥐·해골 전투 9포즈 (2026-10-03)

갓파 재저작 기본 그림에 대한 긍정 평가와 후속 전투 에셋 요청에 따라 이 네 종을 새 원본으로 배선했다.
모두 native64, 192×192 시트·9포즈·64px 초상이다. 늑대와 해골은 기존 48px 셀을 64px로 바꿨고,
ID·경로·공격 이동 유형·대기 속도는 유지한다. 기본 자세는 직전 네 그림의 픽셀과 완전히 같다.
팔·다리·머리·턱·날개·검·방패의 원본 좌표를 관절별로 바꿔 그린다. 쓰러짐은 네 종 각각 별도 그림이다.
`kappa-redraw-draft.py`, `monster-redraw-studies.py`, `study_motion.py`가 원본이고,
`python3 scripts/asset-gen/pixel-enemy/build-study-battles.py`가 네 종 재생성 진입점이다.
공용/개별/retirement 생성 경로도 registry가 이 원본을 부른다. 초상·접촉 경계·자료집·PWA 캐시 v8 갱신.
출처와 파일 계약은 `tiledata/monster-battle-four/README.md`, 저작/실제 전투 확인은
`verify-shots/monster-battle-four/SUMMARY.md` 및 `runtime/SUMMARY.md`를 본다.
공용 파일의 로컬 변경이며 사용자 정본 프로젝트를 저장했다는 뜻은 아니다. 아래 일괄 초안 반려는 별도 기록이다.

## 첫 일괄 손 도트 리프레시 · 반려 기록 (2026-10-03)

**그림 검토 상태: 사용자 반려.** 아래 139종 리프레시는 미승인 로컬 초안이다.
형식·런타임 확인이 그림 승인을 대신하지 않는다. 별도 갓파 재저작 초안은 사용자 긍정 평가를 받았고,
후속 늑대·박쥐·해골 기본 그림은 `verify-shots/monster-redraw-studies/README.md`의 검토 초안이다.

승인된 청록 히드라를 기준으로 공용 전투 몬스터 **140종·1,260칸**을 정리한다.
히드라의 승인 그림은 유지하고 나머지 139종의 원본 그림과 관절별 9포즈를 다시 저작했다.
`scripts/asset-gen/pixel-enemy/refresh/manifest.json`이 범위이며, `run.py`가 전체/종별 재생성 진입점이다.
기존 48·64·96px 셀, 공용 ID·경로·이동 유형·대기 속도는 그대로 쓴다. 원본은 최종 격자의
정수 픽셀·알파 0/255이고, 포즈를 합친 팔레트 상한은 32색이다(히드라 승인판은 22색).
초상은 시트 첫 칸과 완전히 같은 픽셀이다. 기존 개별/retirement 생성 명령도 새 원본으로 연결한다.
공용 자료집 설명과 그림 해시, 접촉 경계, PWA 자산 캐시(v7)를 함께 갱신한다.
사람이 선택한 별도 수집용 `generated-enemy-sparkit-fire`와 사용자 업로드 우선권은 기존 계약을 따른다.
실제 런타임 증거는 `verify-shots/monster-refresh/runtime/SUMMARY.md`, 저작 설명과 전후 비교는
`tiledata/monster-refresh/README.md`, `verify-shots/monster-refresh/SUMMARY.md`를 본다.
공용 파일 작업이며 사용자 프로젝트 행/SQLite를 수정하지 않는다. 임시 플레이어 fixture 저장은 정본 저장 근거가 아니다.

## 히드라 새 디자인 9포즈 (2026-10-03)

`generated-enemy-hydra-three`는 청록 비늘·산호 지느러미·큰 왼쪽 꼬리의 새 손도트로 교체했다.
기존 96px 셀 3×3, `breath`, 대기 200ms 계약과 리소스 ID는 같다. 대기 3칸, 준비·이동·공격·복귀·
피격·쓰러짐 9칸을 `scripts/asset-gen/pixel-enemy/hydra-three.py`의 관절 좌표로 저작한다.
머리와 목은 독립적으로 움직이고, 쓰러진 몸·목·사지·꼬리는 별도 그림이다. 모든 칸은 접지 y=92다.
같은 PNG 주소의 이전 디자인이 남지 않도록 `public/sw.js`의 PWA 자산 캐시를 v6로 바꾼다.
같은 원본을 humanoid 일괄 생성도 불러오므로 재생성해도 이전 그림으로 되돌아가지 않는다.
출처·재현은 `tiledata/pixel-enemies/hydra-three/README.md`, PNG 재로드·동작 확인·실제 전투 증거는
`verify-shots/hydra-redesign/SUMMARY.md`를 본다.

## 은발 여검사 손 도트 (2026-10-03)

공용 전투 피커 **손 도트 전투 · 은발 여검사**는 `charset-battler-silver-swordswoman`이다.
기존 48px 3×8 전투 시트와 3×7 시전 시트 계약을 그대로 사용한다. `charsetBattlers.ts`의 명시
선택 항목이며 자동 걷기 칩 대응은 없다. 배우의 `battleCharacterResourceId`에 선택하면
리졸버·전투 피커·웹 내보내기가 같은 카탈로그로 전투 PNG와 시전 PNG를 처리한다.
원본 이미지 없이 `scripts/asset-gen/charset-battler/silver-swordswoman.py`에서 직접 찍었다.
출처와 재현은 `tiledata/charset-battlers/silver-swordswoman/README.md`, 런타임 확인은 `scripts/qa/runtime/silver-swordswoman.mjs`.
사용자 프로젝트 저장소를 수정하는 작업은 아니다.

## Starter 그림 제거 (2026-10-03)

사용자 지시로 `public/assets/generated/starter/` 전체를 삭제했다. 이전 체크아웃 221파일 중 최신 main에
남아 있던 starter 파일과 별도로 옮겨진 옛 manifest를 이번 변경에서 제거했다. 영웅 정면 전투 시트,
얼굴·캐릭터셋, 몬스터, 아이템, HUD 아이콘과 `hires/`·`idle/` 파생본이 대상이다.
이 문서 아래의 starter 시트·애니메이션 제작 설명은 삭제 전 기록이며 복구 지시가 아니다.

- `generatedAssetResourceResolver.ts`의 삭제된 리소스는 URL이 `null`이다. 이름 기반 몬스터
  추측으로 삭제한 그림을 다른 그림에 연결하지 않는다. starter 승격 경로도 해석하지 않는다.
- `builtinGeneratedResourceIds()`는 사용 가능한 등록만 반환한다. 저장본의 ID를 계속 읽을 수 있도록
  `collectResourceIds`만 `builtinGeneratedResourceIds(true)`로 삭제된 ID도 허용한다.
  업로드로 같은 ID를 직접 소유한 프로젝트는 그 업로드를 계속 사용한다.
- `oprnGeneratedAssetPlan.json`의 해당 항목은 `rejected`, 승격 경로·해시는 `null`이다.
  starter의 정면 idle·확대 시트·낱장 얼굴 및 이미지 검수 경로는 카탈로그에서 제거했다.
- CSS와 `runtimeAssets.json`, 웹 내보내기에서 삭제한 PNG 경로를 제거했다.
  상태 메뉴의 삭제된 아이콘은 기존 글리프를 표시한다.
- 얼굴 분할기는 starter 시트를 입력으로 받지 않는다. `gen-hero-battle-grok.mjs`,
  `gen-battler-hires-sheets.mjs`, `gen-battler-idle-strips.mjs`는 중단하며,
  승격 도구는 명시적 목적지 없이는 승격하지 않고 starter 목적지를 거부한다.

기존 프로젝트가 이 ID를 갖고 있어도 삭제한 그림은 나오지 않는다. 프로젝트의 저작 데이터나
SQLite 저장소를 자동 변경하는 이관은 수행하지 않는다.

## 히드라 첫 도트 재저작 기록 (2026-10-03)

아래는 16색 첫 판의 기록이다. 현재 배포 PNG는 위의 청록 디자인 22색·9포즈다.

- `generated-enemy-hydra-three`를 96px / 16색 / 알파 0·255의 직접 저작 도트로 교체했다.
  셋으로 갈라진 목·뿔·배판·발톱·꼬리와 대기/공격/피격/쓰러짐 아홉 칸이 있다.
- 원본 `scripts/asset-gen/pixel-enemy/hydra-three.py`; 일괄 humanoid 생성기도 같은 원본을 쓴다.
  공용 시트·초상 경로와 ID는 유지한다. 자료집 관찰/해시도 현재 PNG에 맞췄다.
  같은 PNG 주소의 이전 그림이 남지 않도록 PWA 자산 캐시를 v5로 비운다.
- 실제 `retro2003` 플레이어에서 네 native 걷기 칩 아군과 캡처했다.
  `scripts/qa/runtime/hydra-rm2003.mjs` → `verify-shots/hydra-rm2003/SUMMARY.md`.
  starter 요청 0건, 런타임 오류 0건. 재현용 fixture이며 정본 프로젝트 저장 증거는 아니다.
- 저작/재생성 계약은 `tiledata/pixel-enemies/hydra-three/README.md`.
  세션 규칙에 따라 로컬 gates/vitest/typecheck는 실행하지 않았다.
- PR CI가 발견한 RTP 폐기 후 타입 오류는 상류 #1922 수정으로 통합했다.
  battle/monster 목록이 비어도 `readonly EasyRpgRtpAsset[]` 조회 계약을 유지하며,
  생성기는 빈 카테고리 목록도 올바른 타입으로 출력한다.

## 옛 전투 그림은 deprecated/ — 지금 전투에는 도트·포켓몬 그림만 (2026-10-03)

사용자 신고 「자꾸 옛날 그래픽을 꺼내온다」. 스킨을 지울 때 목록에서만 빼고 기본값·폴백·불러오기 재주입을 남겨 둔 것이 원인이었다.
옛 그림 파일은 `deprecated/public/...`(앱이 싣지 않는 곳)으로 옮겼고 목록은 `deprecated/README.md`. **옛 id 는 지우지 않는다** —
저장본·공용 장소 약 180개가 들고 있고 `resourceReferenceValidation` 이 모르는 id 를 오류로 막으므로, 리졸버 별칭으로 지금 그림을 가리키게 했다.

- **배경**: 기본 배경 `DEFAULT_BATTLE_FIELD_BACKGROUND_ID` = `battle-scenery-forest`. `normalizeBattleFieldBackgroundId` 가 옛 숲 레퍼런스 → 숲, 은퇴 스킨 배경·EasyRPG 하늘 → 풀밭 겹 배경 id 로 바꾼다(적 그룹 불러오기·전투 배경 결정·`battleFieldDom` `effectiveBackdropId` 공통).
  retro2003 스킨 기본 배경도 `battle-scenery-plains`. 첫 프레임에 보이던 CSS 숲 그림(`07-640-scene-turn-ribbon.css`)과 겹 배경 실패 시 숲 그림(`battleScenery.ts` `paintFallback` → 같은 지형 `preview.png`)을 걷어냈다.
  포켓몬은 `pokemonBattleBackdropId`(`battleBackdrop.ts`)가 `battle-scenery-*` 를 `battle-skin-pokemon-backdrop`(CSS 가 숨기는 GBA 줄무늬 바닥 표지)로 돌린다. Scarloxy·업로드 그림은 그대로.
- **파티**: 걷기 칩 대응 전투 시트가 없는 배우(현대 교복 `oprn-charset-modern1~3`, 업로드·생성 영웅 칩, 옛 프로젝트)는 **자기 걷기 칩 한 칸**으로 선다(2026-10-30, `partyWalkChipBattler` + `src/player/battleWalkChipBattler.ts`). 왼쪽 보기 행의 기존 세 칸만 쓴다 — 대기 가운데 칸, 걸어 나가기·돌아오기 0→1→2→1 순환(WAAPI), 때리기·시전 내디딘 칸, 승리 정면 칸, 쓰러짐은 같은 칸을 눕히고 흐리게. 새 그림은 만들지 않는다. 24×32 칸 × `BATTLE_ASSET_PIXEL_SCALE`(사람 키가 전투 시트와 같다), 노드 상자 96px·발 여백 6px 는 인라인으로만 맞춰 스킨 CSS 를 건드리지 않는다. 노드 표식 `data-walk-chip-battler`. 걷기 칩 주소를 못 풀 때만 예전처럼 `retroFallbackPartyBattler(index)`(도트 actor1-0 / actor1-5)로 물러난다. 내보내기는 걷기 칩과 두 기본 도트를 함께 싣는다. `skinPartySpriteUrl` 은 포켓몬만 쓴다.
- **효과**: retro2003 은 연출 계약 없는 DB 애니메이션(일반 공격·아이템·계약 없는 기술)을 `battleDom.ts` `retroPixelAnimation` 이 같은 계열의 도트 효과 `anim_px_<key>`(pixel-fx 17종, `src/assets/retroPixelAnimations.ts`)로 바꿔 그린다. 업로드 시트는 그대로.
  `anim_hit`·`anim_sword`·`anim_arrow` 는 번들 효과 시트(tackle-impact·slash-steel·projectile-shot)로 바꿨고, `ensureBundledBattleAnimations` 가 불러올 때 EasyRPG Blow·Sword1·Arrow 를 가리키는 기록을 고친다(기본 id 는 기본값으로, 저자 기록은 그림 칸만). 포켓몬 효과는 그대로.
- **적**: EasyRPG Hornet·AI 고치/씨앗은 고르기·조수 목록에서 빠지고 id 는 도트 말벌·Scarloxy 뒷모습 별칭. 숲 말벌 종족·이슬마을 적 4종은 도트 몬스터로 옮겼다.
- **캐시**: 도트 적 그림이 같은 주소에서 바뀌어 PWA 가 옛 그림을 내놓았다 — `public/sw.js` `CACHE_NAME` v4.
- 이후 starter 제거: 영웅 48px·고해상도 전투 시트와 나머지 starter 파일도 사용자 지시로 삭제했다(위 절). 커뮤니티 플레이어 번들은 별도 커뮤니티 저장소가 릴리스 artifact를 갱신할 때 다시 설치한다.

## 캐릭터별 전투 동작 (2026-10-03)

공용 배우 136종의 11계열 프로필, 현재 직업/무기 반영, 편집 설정과 시트 접촉점 277개는
[캐릭터 전투 동작](character-battle-motion.md)을 따른다. 공용 연출과 통상 공격이 같은 프로필을 읽으며
기존 마법 영창과 직접 저작 경로를 보존한다.

- **걷기 칩 시트를 전투 시트로 적으면 무시한다(jrpg-loop-1)**: `resolvePartyBattleCharset`(charsetBattlers.ts)은 `battleCharacterResourceId` 가 걷기 칩 시트(`characterResourceId` 와 같거나 `oprn-charset-*`·`easyrpg-charset-*`)이고 전투 전용 칩(`charset-battler-*`)이 아니면 저작 시트로 치지 않는다 — 그대로 그리면 288×256 시트가 작은 칸 수백 개로 깔려 전투 화면 오른쪽이 군중이 됐다(조수가 `oprn-charset-heroes1` 을 양쪽에 적은 ct2). easyrpg 칩이면 대응 전투 칩으로, 아니면 그 배우의 걷기 칩 한 칸(위 「파티」)으로, 그것도 못 풀면 호출자의 기본 도트(`retroFallbackPartyBattler`)로 물러난다.

## 전투 스킨은 둘뿐 — retro2003(RM2003식) / pokemon (2026-10-02, 사용자 결정 「RM2003 식만 남기고 정리」)
- **스킬 목록은 폭을 넓힌다(jrpg-loop-1)**: retro2003 에서 스킬·아이템 하위 메뉴가 열려 있는 동안 명령 호스트를 파티 창 폭까지 넓힌다(`_retro2003.css`). 이름 잘림(「십자…」) 해소. 속성 배지는 `skillElementBadgeLabel`(battleCommandDom.ts)이 기본 영문 속성명(Sword·Fire…)을 한글로 바꾼다.
- **스킬 목록 행 배치(2026-10-29)**: 무기 꼬리표(「검」)는 이름 바로 뒤에 붙고, 비용 배지(MP n)만 `margin-left:auto` 로 오른쪽 끝에 민다(`_rm2000.css` 하위 메뉴 `.battle-command-text` 가 space-between 이던 때는 꼬리표가 행 가운데 떴다). retro2003 측면 전투에서 「뒤로」 행은 머리줄(「스킬」) 오른쪽에 앉는다(`_retro2003.css`, grid-row 1) — 목록 끝 행이면 기술 3개만으로 4행 스크롤포트가 차서 「▾」 가 기술 행 위에 떴다. 기술이 4개 이상이면 「▾」 는 여전히 뜬다. 증거 `ledger/evidence/camera/battle-skilllist-{before,after}.png`.
- **목록 키 순환은 위·아래가 대칭이다(2026-11-26).** 머리줄 오른쪽의 「뒤로」는 순환에 낀 한 자리다: ↑ 로 첫 행 위에서 「뒤로」, 한 번 더 누르면 맨 아래 행. ↓ 로 맨 아래 행에서 「뒤로」(`moveMenuCursor` 의 랩이 먼저 위쪽 「뒤로」 행을 고른다), 한 번 더 누르면 첫 행. 일반 랩은 가로 어긋남에 벌점을 줘 오른쪽 「뒤로」를 건너뛰고 첫 행으로 갔다. 시험 `test/playerSuite.test.ts`(좌표를 흉내 낸 getBoundingClientRect).

- 등록 스킨은 `retro2003`·`pokemon` 둘(`BattleSkinId`·`BattleUiStyle` 도 둘). 창 색만 다르던 측면 여섯
  `rm2003`(유리)·`octopath`(먹빛)·`chrono`(청람)·`bravely`(세피아)·`ff`(코발트)·`goldensun`(금갈색)을 **지웠다** —
  레지스트리·배치·`_retro-themes.css`(파일 삭제)·`_glass-variants.css` 코발트 테두리·전환 넷(wipe-blue·focus-blur·sweep-cyan·brave-shift)·
  스킨별 ATB 가속(`runtime.ts`, 이제 `atbSpeed` 하나)·모험 JRPG 장르 기본(`genrePresets.ts` 의 `battleUiStyle ??= "ff"`).
- 저장된 옛 id 는 `resolveSkinId` 가 `retro2003` 으로 풀고 `normalizeSystem` 이 지운다. 이때 꾸밈을 안 건드린 프로젝트(battleLook 에
  preset·window 가 없음)는 옛 창 색을 가장 가까운 꾸밈 창으로 옮긴다 — `retiredSkinLookWindow`: 먹빛 → ink, 청람 → teal, 세피아 → parch,
  금갈색 → gold, 유리 → veil, 코발트 → 옮기지 않음(기본 청색 창과 같다). 회귀 `test/battleSkinRegistry.test.ts` · `test/sideOnlyBattle.test.ts`.
- `_glass-variants.css` 의 `:not([data-battle-skin="rm2003"])` 는 `:not([data-battle-skin="pokemon"])` 로 바꿨다 — 매칭은 같고(pokemon 은 유리 묶음이 아님)
  구체도를 그대로 두려는 것. 자료집 전투 화면 탭의 「옛 색 스킨」 안내(`db-battle-method-legacy-skin`)는 지웠다.
- 다른 게임 규칙 칸(리밋 게이지·두 번째 자원·감정 순환 등)과 꾸밈 프리셋 12종은 이번 정리에서 남겼다(사용자 선택).
- 화면과 규칙은 한 쌍이다: `src/project/battleMethod.ts` `applyBattleMethod` — 측면 = `battleUiStyle`·`battleModel` 둘 다 삭제(retro2003 + RM 규칙), 몬스터 = `pokemon` + `gen1`. 자료집 전투 화면 탭과 조수 `set_project_settings battle.uiStyle` 이 이 함수만 쓴다.
- 런타임 코드는 바꾸지 않았다. `battleSystemResourceId` 는 자료집에서 칸만 지웠고 런타임은 여전히 옛 값을 CSS 변수로 옮긴다(소비자 없음). 자료집 쪽 내역은 [editor-database.md](editor-database.md) 맨 위 절.

## 전투는 전부 도트 측면 — 정면 스킨 다섯·몬스터 그림 생성 삭제 (2026-10-02)

사용자 결정(「정면그림들을 아예 배제, 공격적으로. 이제 전투는 전부 RM2003 식」). 예외는 포켓몬풍 몬스터 수집(`pokemon` 스킨) 하나.
**이 절보다 아래에 나오는 `rm2000`·`dragonquest`·`mother`·`mv`·`vxace` 정면 스킨 서술(유리 정면 필드·뒷모습 파티·`RM2000_PARTY_SLOTS`·박스/링 HUD)은 이력이다.**

- **스킨**: 위 다섯(+옛 별칭 `classic`)을 레지스트리·타입(`BattleSkinId`·`BattleUiStyle`)·배치(`BATTLER_PLACEMENTS`)·전환(psychedelic·curtain-dq·fade)·
  CSS(`_glass-variants.css` 의 boxes·ring·minimal HUD, `05-poses-motion.css` 정면 돌진)에서 지웠다. 남은 스킨: 도트 측면 일곱
  (`retro2003` 기본·`rm2003`·`ff`·`goldensun`·`chrono`·`octopath`·`bravely`) + `pokemon`.
- **미설정 기본이 `rm2000` → `retro2003`**. 스킨을 저장하지 않은 옛 프로젝트(대부분의 fixture·장소 저장본)도 도트 측면으로 열린다 —
  아래 「도트 측면 전투 스킨 retro2003」 절의 「미설정 문서는 rm2000 호환값 유지」 계약을 이것이 대체한다.
  저장된 옛 id 는 `resolveSkinId` 가 `retro2003` 으로 풀고(`LEGACY_SKIN_ALIASES`, `isRetiredBattleSkinId`), `normalizeSystem` 이 로드 때 지운다.
  `data-battle-ui-style="classic"` 은 이 별칭이 아니라 유리 뼈대 표식이라 남는다. CSS 파일 `_rm2000.css` 도 남은 측면 스킨 모두의 유리 뼈대라 그대로다(이름만 옛것).
- **스킨 공용 정면 적 그림**(`battle-skins/sprites/enemy-*.png` 10장) 삭제. `bskin-enemy-<스킨>` 옛 id 는 참조 검증
  (`builtinGeneratedResourceIds` → `resourceReferenceValidation` assert) 때문에 남기고 도트 슬라임 초상으로 푼다.
- **몬스터 그림 생성 제거**: 자료집 적 「AI로 만들기」 칸, 소재 고르기 대화의 몬스터 생성 칸, `generate_image_asset` kind `monster`.
  자료집 「AI로 생성」(적)은 그림을 만들지 않고 LLM 이 도트 몬스터 140종 중 `monsterResourceId` 를 고른다(목록 밖 id → 이름 조각 → 슬라임,
  `aiDatabaseGeneration.ts` `pickPixelMonsterId`). 몬스터 그림 자체(옛 정면 그림 폐기·140종 도트 시트)는 [공용 몬스터 폐기](native-enemy-retirement.md).
- 지운 QA: `battle-frontview` 런타임 시나리오, e2e `battle-rm2000-pixel-qa`·`_rm2000-probe`·`_vxace-shots`. 경계 계약 시험: `test/sideOnlyBattle.test.ts`.
- 증거: player.html 캡처 — `battleUiStyle: "rm2000"` 으로 저장된 프로젝트가 도트 측면으로 열리고 적이 시트로 그려진다. pokemon 은 그대로.

## SNES 식 전투 연출 — 쓰러짐·배경 겹·상태 몸 표시·이펙트 겹치기·화면 필터 (2026-10-02)

- **적 쓰러짐** `EnemyRecord.collapseEffect`(project/enemyCollapse.ts): pixelBreak(FF6 보랏빛 픽셀 분해 0.9s) · bossSink(떨며 붉게 깜빡이고
  가라앉음 1.8s) · flash(하얀 점멸 0.56s) · instant. 생략 = 스킨 기본 소멸. 런타임 `player/battleEnemyCollapse.ts` 는 쓰러지는 순간의 그림을
  캔버스에 떠서(`player/battleSpriteSnapshot.ts` — 정적 img·도트 시트 배경·확장 배틀러 셋 다) 원래 그림은 인라인 `visibility:hidden`,
  캔버스만 움직인다 — 격파 CSS 가 스킨마다 특정도 높게 얽혀 있어 CSS 로 덮지 않는다. 시작점은 둘: 도트 측면 스킨은 막타 순간
  `retroDamage`, 그 밖은 `syncEnemyNode` 의 격파 전이. 한 노드에 한 번(`data-collapse-state`).
  - 함정 1: 계산 스타일·상자는 **await 전에** 뜬다. 도트 적은 막타 직후 dead 칸(녹은 웅덩이)으로 바뀌어, 이미지 로드 뒤 읽으면 쓰러진 칸이 분해됐다.
  - 함정 2: 캔버스 자리는 `getBoundingClientRect` 로 잰다. 스킨이 그림을 transform 으로 세워 offsetLeft/Top 은 70~300px 어긋났다.
  - 함정 3: 도트 적은 격파 칸이 녹은 웅덩이(dead)라, 연출이 있는 적은 `retroPixelEnemyCell` 이 dead 대신 맞은 칸(hit)을 고른다 —
    아니면 웅덩이 0.8초 → 서 있는 모습으로 연출 시작 = 「죽었다 살아나 다시 죽음」으로 보였다.
  - 결판 막타면 시퀀서가 `collapseHoldMs`(= `remainingEnemyCollapseMs`, 최대 2.2초)만큼 결과 도장·패널을 미룬다 — 보스 가라앉기(1.8초)가
    「승리」 띠에 덮였다. 시작 시각은 `data-collapse-ends-at` 에 동기로 적는다.
- **배경 겹** `TroopRecord.backdropLayers`(project/battleBackdropLayers.ts, 최대 4): fog·clouds·mist·rain·snow·embers·stars·lightRays 프리셋
  (그림 없이 CSS 그라디언트) 또는 저자 그림. 뒤 겹은 `.battle-backdrop` 안 z 1(겹 배경 지형 카메라 위), 앞 겹(front)은 필드 z 25(배틀러 앞, 색조 층 30 아래).
  `backdropAnimation` 은 겹 배경 스킨(기본 retro2003 등 도트 측면)에서 지형이 덮어 안 보이지만 겹은 모든 스킨에서 보인다.
- **상태 몸 표시**: 오라에 sleep-zzz · paralyze-spark · silence-mute · confuse-stars · charm-heart · burn-ember 추가, 기본 상태 id 와
  몬스터 주 상태(gen1MajorStatus)로 자동. 입자 층은 이제 **모든 스킨**(몸 색 필터는 retro 만). 층은 노드가 아니라 그림의 **불투명 픽셀 상자**에
  맞춘다(`fitAuraLayerToSprite`) — 도트 칸은 144px 중 아래 ⅓ 만 몸이라 노드 기준 top% 에 둔 Z 가 허공에 떴다.
- **이펙트 셀** `BattleAnimationCell.rotation`·`mirror`, 레코드 `BattleAnimationRecord.blendMode`. 섞기는 셀이 아니라 레코드에 —
  `.battle-animation-layer` 가 z-index 로 자기 스태킹 컨텍스트라 노드에만 걸면 투명한 층과 섞여 아무 일도 없다(실측). battleDom 의
  MutationObserver 가 섞는 이펙트가 든 동안 층 자체에 mix-blend-mode 를 건다(그동안 같은 층 다른 이펙트도 같이 섞임).
- **화면 필터** `system.displayFilter`(project/displayFilter.ts): scanlines · crt. `createPlaySurface` 가 `.play-stage` 맨 끝에 층을 두고
  직계 자식이 바뀌면 다시 끝으로 옮긴다(전투·메뉴가 나중에 붙는다). 깜빡임 없음.
- 캡처: `node scripts/qa/runtime/battle-fx.capture.mjs --out /tmp/battle-fx [--skin rm2003] [--filter scanlines]` — 오라 판은 스크린샷,
  쓰러짐·이펙트 판은 영상(webm, swiftshader 스크린샷은 장당 0.5s 라 0.9s 연출을 못 따라간다). 전투 이벤트 페이지는 **행동 뒤**에 검사되므로
  상태를 거는 시험은 한 명이 한 번 행동해야 한다.
- 조수: `read_directing_guide` 의 「전투 연출」 절, 능력 색인 `battle-presentation`, 도구 칸 upsert_enemy.collapseEffect ·
  upsert_troop.backdropLayers · upsert_state.battleAura · upsert_battle_animation.blendMode · set_project_settings.displayFilter.

## 포켓몬 참고 스킨과 실제 뒷모습 (2026-09-20)

- `20-pokemon-skin.css`의 Reference 블록은 민트 줄무늬 필드, 타원 발판, 좌상 적/우하 아군 상태창, 2×2 색상 명령창을 소유한다. 몬스터 루트만 `.battle-pokemon-root`로 표시해 일반 액터 명령과 강제 교체의 스크롤 계약을 보존한다.
- 루트 명령 순서는 싸운다/가방/몬스터/도망간다이며 레벨·체력·기술 횟수와 질문을 한글로 표시한다. 타입 배지는 실제 종족과 원소 이름에서만 만든다. 풀·독·벌레는 코드 기반 픽셀 아이콘, 나머지는 원소 이름 첫 글자를 쓰며 한글 접근성 이름을 유지한다.
- 포켓몬 기본 배경은 스킨 배경으로 해석한다. 명시적 전투/부대/지형 배경의 우선순위는 유지한다.
- `MonsterSpeciesGraphic.backResourceId`가 있고 파티 방향이 back일 때 실제 뒷모습을 표시하며 반전하지 않는다. 없으면 기존 정면 리소스 fallback을 유지한다. 기본 스킨 배틀러 별칭은 에디터 카탈로그의 모슬링/라르베아를 사용한다. 후면 자산이 없는 아군은 기존 정면 그림의 방향을 유지하고, 후면처럼 보이려는 강제 1.85배 확대/반전을 하지 않는다. 저작된 종족 그래픽은 임의 교체하지 않는다.
- 출하 player 브라우저 관측은 `scripts/qa/runtime/pokemon-reference-fixture.mts`와 `pokemon-reference.probe.mjs`. 임시 계약 fixture이며 저장되는 데모 콘텐츠가 아니다. 증거/제약은 `docs/reviews/2026-09-20-pokemon-reference.md`.

# Runtime Battle Behavior

## 전투 적대 리뷰 후속 수정 (2026-09-30)

원본 14건과 수정 후 근거는 `docs/2026-09-30-battle-adversarial-review.md`와 `docs/2026-09-30-battle-fixes.md`.

- strict는 행동을 모은 뒤 **양쪽 실행 직전** 행동불가 상태를 다시 검사한다. 무효가 된 행동은 HP·MP를 쓰지 않는다.
- gauge의 모든 생존자가 `freezesGauge`인 경우에만 `1000 / skinHasteMultiplier` ms 시뮬레이션 시계를 사용한다. 사이클마다 상태 upkeep·쿨다운·turn·트룹 이벤트를 진행한다. 유한 스톱은 회복하고 영구 스톱은 기존 200사이클 교착 종료에 도달한다. 일반 게이지 진행과 Gen1은 이 시계를 쓰지 않는다.
- `randomSkillFrom`은 대상별로 다시 뽑지 않고 **시전 한 번에 하나**를 선택한다. 선택 기술의 scope·area·부활 대상 조건을 적용하며 원래 기술의 자원 소비와 입력 배율을 유지한다.
- HP 비용/매 타격 흡수는 `battleSkillVitals.ts`, 상태 속성/장비 방어/타입 배율은 `battleElementModifiers.ts`를 런타임과 예측이 공유한다. 예측 클론에서 비용을 한 번 소비하고 매 타격 뒤 활력·상태·감정 전이를 반영한다. 확률 효과·분산·빗나감·크리티컬은 기존 예측 정책을 따른다.
- 포획은 battle snapshot에 쌓고 `playSceneBattle`의 취소 가능한 퇴장 연출이 모두 끝난 뒤 볼 소비와 함께 세션에 커밋한다. 중단은 둘 다 반영하지 않는다. 터미널 패배에는 포획을 지급하지 않는다.
- 입력 프롬프트 동안 AUTO·명령 실행·Active ATB tick을 멈춘다. 완료 콜백은 열 때의 배우·turn·phase 소유권이 그대로인 경우에만 실행한다.
- 열린 기술 메뉴는 연계 배우의 ready 경계와 HP·MP·상태·기술·PP·쿨다운·게이지 자원·장비 변경에 따라 갱신한다. 매 ATB 소수점 변화마다 DOM을 재생성하지 않는다.
- 결과 단계의 retro2003 메시지창은 숨겨 승리 요약과 겹치지 않는다.
- 타임라인/행동 결과는 정확한 `skillId`를 전달한다. 이름 조회는 ID 없는 과거 엔트리에만 사용한다. 배우/적 위치·시트는 실제 시전자 편, 타임라인/레이어는 선택 계약, 대상 편은 저작 scope가 결정한다. 양쪽은 직업/몬스터 계약을 서로 빌릴 수 있고 적의 scan 등 special 엔트리도 ID로 연출을 시작한다. 훔치기·조사·청마법(`applySpecialSkill`)의 `skill.animationId` 는 결과 `special` 엔트리에 붙는다(`attachAnimationToLatestTimeline`, 2026-10-31) — 화면은 엔트리에 붙은 애니메이션만 재생하므로, 전에는 이 셋의 애니메이션이 어느 스킨에서도 안 떴다.
- charset `-cast` 동반 자산은 공용 resolver와 웹 내보내기 수집에 들어간다. 하위 경로·inline 내보내기도 같은 resolver를 사용한다.
- 반복 타격이 명시된 기본 로스터 38개는 `mechanic.hits`를 저작했다. 삼연격/삼단 찌르기 각 `[0.4,0.4,0.4]`, 2연타 `[0.6,0.6]`, 러시는 `[0.25,0.25,0.25,0.5]`. 단순 flurry 모션만으로 타수를 추론하지 않는다. 기존 프로젝트의 동일 ID 저작 레코드를 덮어쓰지 않는다.

## 레트로 기믹 편집 가능화 (2026-09-30)

스킬 `area`·`comboActorIds`, 상태 `freezesGauge`·`forcedAction`·`physicalDefenseMultiplier`·`magicDefenseMultiplier`·`elementRates` 는 이제 자료집 스킬/상태 탭에서 고친다(칸 목록·저장 경로: [editor-database.md](editor-database.md) 같은 날짜 절). 런타임 의미는 아래 「스킬 기믹 명시화」·「연계기 · 위치 범위기」 그대로다. 기본 DB 상태 8종·확장 직업 6종은 기존 프로젝트에도 `ensureRetroRosterRecords` 가 빠진 것만 심는다([runtime-project-schema.md](runtime-project-schema.md)).

## 로스터 전 묶음 기믹 (2026-10-01)

로스터 992 스킬 전부(16 묶음, 124 직업)에 `mechanic` 칸이 들어갔다. 예전엔 a1(7직업)만 있었고 나머지 936개 중 622개(66%)가 순수 1타 데미지였다.
규칙 검사는 `node_modules/.bin/vite-node --script scripts/qa/retro-skill-mechanics-check.mts [--batch <묶음>]`(오류: 없는 상태 id · 직업의 순수 1타 3개 이상 · 기믹 4종 미만 · 필살기 순수 1타 · 전체 공격인데 연출이 한 대상에만 · `state_death` add). 경고는 이름·설명 낱말이 약속한 효과가 레코드에 없을 때(낱말 검사라 오탐 있음 — 「석화 피부」 같은 자기 강화).
- `state_death` 는 **해제(부활)만** 엔진이 안다. add 로 거는 즉사는 `applyStateEffects` 가 레코드 없는 상태로 보고 조용히 건너뛴다.
- 층 앵커만 바꾼 스킬 4개(`target`→`allTargets`: 가시 회전·버섯 고리 춤·바위 비·꼬리 휩쓸기) — 전체 공격인데 이펙트가 한 적에게만 떴다.

## 힘 모으기 · 게이지 밀기 · 변신 · 소환 (2026-10-01, B)

- **힘 모으기 `SkillRecord.chargeTurns`(1~3)** — 런타임 장부 `pendingCharges`(runtime.ts). 정한 차례엔 `kind:"special", charge:true` 예고 줄만 남기고(「X가 Y를 준비한다! (N턴 뒤)」), 자기 차례가 N 번 더 오면 저장한 명령/행동을 발동한다. 아군은 `applyActorCommandEffect` 앞의 `actorChargeStep`, 적은 `executeEnemyTurnAction`(gauge·strict 둘 다 이 길). 반격·최후의 일격(drainCounters)은 모으지 않는다. 모으는 동안 아군 메뉴는 열리지 않는다(gauge: tick 의 분기, strict: `queueBerserkStrictCommands` 가 저장 명령을 넣는다). 발동 때 MP·봉인으로 못 쓰면 「모은 힘이 흩어졌다」. 쓰러지면 장부에서 지운다(`dropDefeatedCharges`). 충전 끊기 `SkillRecord.chargeBreak`(피해 누계·속성·상태) — `noteChargeBreak` 가 `recordTimeline` 에서 판정해 장부를 지우고 `chargeBroken` 줄을 다음 명령 앞에 낸다, 적은 다음 차례 휘청거림(`chargeStaggeredIds`). 자세히는 `editor-ai-tools.md` 「충전 끊기」.
  - 예고 줄에 **skillId 를 싣지 않는다** — 실으면 연출 재생기가 시전으로 보고 시전자 위에 착탄 연출을 튼다(녹화 실측). 시퀀서는 `charge` 줄이면 명령 줄(「…을 사용했다!」) 없이 예고 문장만 읽는다.
  - 스냅숏 `BattleBattlerSnapshot.charging {skillId, skillName, turnsLeft}` → DOM `data-charging` + `.battle-charge-mark`(머리 위 「기술 · 남은 차례」 띠), 몸은 금빛 떨림(28-retro-state-aura.css, 모든 스킨).
- **게이지 밀기 `SkillRecord.gaugeShift`(-100~100)** — ATB(gauge) 흐름에서 명중한 대상의 `gauge` 를 타마다 옮긴다(`shiftGauge`). 음수 = 늦추기, 양수 = 아군 앞당기기. 대상당 「행동이 늦춰졌다/빨라졌다」 special 한 줄. strict 는 무시.
- **변신 `StateRuntimeEffects.transformResourceId`** — 스냅숏 `transformResourceId`(원래 `battleCharacterResourceId` 는 그대로). DOM `presentedForm` 이 상태 장부(stateView)를 따라 「…에 걸렸다!」 줄에서 그 노드만 새 그림으로 다시 만든다(`data-battle-form`, `.battle-actor-transformed` 펑). 아군은 `party-pixel-<칩>`·전투 시트 id, 적은 몬스터 그림 id. 배지 `FRM`(id 에 `form_`). 기본 상태 `state_form_stone` 바위 둔갑(이끼 골렘, 방어 1.8·민첩 0.7) — 너구리 「둔갑」.
- 로스터 재연결(`verify-shots/retro-btl-b/reconnect.py`): 게이지 — 시간 화살 -40·시간 도약 -25·갱도 진동 -25·데드아이 -30·신호탄 +30·귀족의 명령 +30·돛을 올려라 +25. 모으기 1턴(위력 약 1.7배) — 원소 대융합·영혼 수확제 300, 화염 브레스(용인) 120, 외눈 광선 130. 기믹 어휘 `gauge`·`charge`(retroSkillMechanics.ts).
- **소환 `SkillRecord.summonResourceId`(파티원 도트 시트 `party-pixel-<칩>`)** — 그림만이다(위력·타수·상태는 레코드 그대로). 연출 재생기 `startPlayer`(retroSkillChoreography.ts)가 `playSummon` 으로 `.retro-summon` 노드를 깐다: 시전자 앞에 번쩍(windup) → 첫 계획 착탄의 32% 에 출발(move) → 대상 앞 도착(attack, 첫 착탄 시각) → recover → 사라짐. 시트는 왼쪽을 보고 그려져 있어 적이 부르면 `scaleX(-1)`. 대상이 자기 편(side ≠ enemies)이면 달리지 않는다. 감속 모드는 대상 앞 attack 칸 한 장. 연출 계약(재생기 계획)이 없는 스킬에는 나타나지 않는다. 노드는 `player.nodes` 라 재생이 끝나면 함께 지워진다.
  - 로스터: 불의 정령 → 업화(monster3-6), 거인의 주먹 → 흙 골렘(monster2-4, motion leap-strike→cast — 시전자가 뛰어들지 않는다), 지니 정령 소환 → 이끼 골렘(monster4-5), 백수의 왕 → 사자(animal-7). 기믹 어휘 `summon: "<칩>"`. 조수 `upsert_skill` 은 모르는 시트 id 를 거부하고 후보를 준다(`summon-sheet-not-found`).
  - 녹화 하네스가 `summons`(칸 순서·이동)를 증거로 남기고 끝난 뒤 `.retro-summon` 이 남으면 실패로 본다.
- 재생 오라를 키웠다: 몸이 초록으로 숨 쉬고(aura-regen), 반짝이 두 겹(::after 반 박자)과 발밑 빛기둥(::before).
- 녹화 하네스 `--enemy-skill <id>`(적이 통상 공격 대신 그 스킬). 증거: 프로브 `verify-shots/retro-btl-b/probe.mts`(gauge·strict 양쪽 예고 → 발동, 모으는 중 메뉴 0회, 게이지 100→40), 녹화 `verify-shots/retro-btl-b/run.sh`.

## 반응·표적 상태 7종 — 반격·도발·감싸기·회피·리플렉·리레이즈·선고 (2026-10-01)

`StateRuntimeEffects` 에 7칸이 늘었다. 엔진(`battleStates.ts` 의 `stateBehavior` → `runtime.ts`)·자료집 상태 탭(`databaseStateRecordView.ts` 의 `retroGimmickControls`)·조수 스키마(`dbTools.ts` 의 `stateRuntimeEffectsSchema`)가 같은 칸을 읽는다. gen1 규칙 모델에서는 모두 꺼진다.

| 칸 | 기본 상태 | 런타임 의미 |
|---|---|---|
| `counterChance` % | `state_counter` 반격 60 | 물리 타격(통상 공격·attack 계열 스킬)에 맞으면 그 **행동이 끝난 뒤** 통상 공격으로 되받는다. 행동당 한 번(`pendingStateCounters`), 반격끼리는 이어지지 않는다(`resolvingStateCounter` — 적 `reactions` 반격도 이때 막힌다). 타임라인 `kind: "counter"` 의 `side` 가 반격하는 쪽이고, 시퀀서는 아군 반격이면 배우 이름으로 「○○의 반격!」을 쓴다. 아군 반격은 `beginTimelineAction()` 으로 새 행동 번호를 뗀다. |
| `taunt` | `state_taunt` 도발(방어 1.2배) | 상대가 단일 대상을 고를 때 도발 상태인 쪽으로 후보를 좁힌다(`tauntCandidates` — `chooseBasicEnemyTarget`·단일 스킬 대상 고르기). **효용 점수에 더하지 않는다** — 효용은 행동 선택에도 쓰여 적이 기술을 고르는 방식까지 바뀐다. |
| `cover` | `state_cover` 감싸기 | HP ¼ 이하 동료를 노린 단일 물리 공격(통상·단일 물리 스킬)을 감싸기 상태의 다른 동료가 대신 맞는다(`coverTarget`, special 문장). |
| `evasionChance` % (최대 95) | `state_evade` 회피 40 | 물리 명중률에서 뺀다(`withEvasion` — 통상 공격 두 경로와 `applySkillHit` 의 attack 계열 피해). |
| `reflect` | `state_reflect` 리플렉 | 단일 대상(enemy/ally, area 없음) 마법 — mind 계열 피해·회복, 또는 support — 이 시전자에게 튕긴다(`reflectedTarget`, 한 번만). |
| `reraisePercent` % | `state_reraise` 리레이즈 25 | 쓰러지면 최대 HP 의 N% 로 일어나고 상태가 사라진다. **아군만**(`applyAutoRevives` 가 장비 자동 부활보다 먼저 본다). |
| `doomTurns` 1~9 | `state_doom` 선고 3 | 걸린 뒤 자기 차례 upkeep 이 N 번 지나면 HP 0(`runStateUpkeep` 이 자연 회복 굴림보다 먼저 본다). 적·아군 모두. 그 차례는 건너뛴다. 엔트리는 `stateUpkeep` 하나(`stateId`·`message` 포함) — 시퀀서는 「상태 이상으로 N 피해」 대신 그 문장을 읽고 팝업도 남은 HP 숫자 대신 상태 이름을 띄운다(amount 는 HP 원장용). 리레이즈가 있으면 곧바로 일어난다. 즉사 기술은 `state_death` add 가 아니라 이것을 쓴다. |

- 기존 프로젝트에는 `ensureRetroRosterRecords` 가 7 상태를 빠진 것만 심는다(`RETRO_GIMMICK_STATE_IDS`). **기존 프로젝트의 스킬 행은 바꾸지 않는다** — 아래 재연결은 새 프로젝트와 기본 DB 에만 들어간다.
- 로스터 21 스킬을 다시 이었다(반격 태세·받아넘기기 → 반격, 도발·덤벼 봐·철갑 도발 → 도발, 대신 받기 → 감싸기, 잔상 회피·분신·신기루·분열·바람 장막·포커페이스·정중한 인사·노련한 눈 → 회피, 어둠의 장막 → 리플렉, 아홉 목숨·불사 → 리레이즈, 죽음의 저주·즉사의 낫·종말의 저주·죽음의 울음 → 선고). 스크립트 `verify-shots/retro-states/reconnect.py`. 검사기는 반격·도발·감싸기·잔상(support 일 때만)·리플렉·불사·선고 낱말을 본다.
- 증거: 헤드리스 프로브 `verify-shots/retro-states/probe.mts`(7종 + 적 선고 → 승리 + 선고·리레이즈 겹침), 출하 플레이어 녹화는 하네스의 새 `--linger N`(스킬을 다 쓴 뒤 N 차례를 방어로 넘기며 적의 차례를 `skill-linger-<조>.gif` 로 찍는다).

## 스킬이 계약 도트 연출을 빌린다 — retroChoreographyId (2026-09-30)

새 스킬은 자기 id 가 계약(`retroClassSkills`·`retroRosterSkills`·`retroMonsterSkills`)에 없어도 `SkillRecord.retroChoreographyId` 가 가리키는 계약의 연출(모션·층·소리·타격 간격)을 그대로 재생한다. 위력·비용·상태·범위는 레코드 값을 쓴다. 조회는 `src/assets/retroSkillCatalog.ts`의 직업/몬스터 resolver를 런타임과 편집기 무대·배지·서명이 같이 쓴다. 모든 계약 종류에 대해 자기 id를 먼저 선택하고 없을 때만 `retroChoreographyId`를 조회하므로 레이어와 타임라인이 같은 계약을 쓴다. 런타임은 타임라인의 정확한 **skillId**로 레코드를 찾으며 ID 없는 과거 엔트리만 이름으로 조회한다. 자기 id 가 계약이면 그쪽이 우선이라 빌린 값은 무시된다. 스킬 복제(편집기·조수)는 사본에 원본 계약 id 를 채운다. 내보내기 플레이어는 `pixel-fx` 폴더 전량을 번들하므로 자산 배선이 더 필요 없다. 증거: `verify-shots/retro-assistant/SUMMARY.md`(새 직업 「화염 검투사」 스킬 8개가 모두 빌린 연출을 재생).

## 프로젝트 연출 레코드 — skillChoreographies (2026-09-30, A1)

계약 카탈로그는 읽기 전용 **기본 연출**이고, 프로젝트가 자기 연출을 `database.skillChoreographies`(id `chor_<slug>`)로 갖는다. 조회는 `resolveSkillChoreography(ref, records?, want?)`(`src/assets/retroSkillCatalog.ts`) 하나: ① 스킬 id 가 계약이면 계약 → ② `retroChoreographyId` 가 가리키는 프로젝트 레코드 → ③ 그 id 가 계약이면 계약. 런타임은 행동의 `skillId`로 저작 스킬을 찾고(옛 ID 없는 기록만 이름 폴백), 편집기 무대·배지와 같은 조회를 쓴다. 자체 계약이 있으면 종류가 다른 조회에서도 빌린 계약으로 대체하지 않는다. 프로젝트 연출은 실제 시전자 종류에 맞춰 합성하고, 빌린 기본 계약은 원래 연출 종류와 실제 시전자 배치를 분리한다. 기본 연출은 프로젝트에 복사하지 않는다. 시트 프레임 폭·칸 수는 `retroFxSheetMeta(key)`(`retroSkillCatalog.ts`) 하나.
- 레코드 `motion` 은 클래스 모션(dash-strike·leap-strike·blink-strike·flurry·spin·cast·shoot·buff·finisher)과 몬스터 모션(lunge·shoot·cast·breath·stomp·buff·finisher)의 **합집합**이다. 층은 최대 8, 레코드는 최대 500.
- 층 옵션 `startMs`(0~5000)·`scale`(0.5~3)·`repeat`(1~6)·`onHit:"each"`(타수만큼 90ms 간격 복제). 옵션이 없는 계약 층의 타임라인은 바이트 그대로다(번들 4436개 타임라인이 기준 커밋과 동일).
- 함정: 단일 대상 다단 스킬은 플레이어가 타수마다 **행동 전체를 다시 재생**한다(계획 hits=1 이 N번). `onHit:"each"` 복제는 여러 대상이 한 계획으로 묶이는 전체 범위기에서 보인다.
- 증거: `verify-shots/retro-choreo-a1/SUMMARY.md`.
- 편집기·조수(A2): 탭 「도트 연출」·갤러리·타임라인 편집기는 `openwiki/editor-database.md` 「도트 연출 탭」, 조수 도구(`upsert_choreography`·`duplicate_choreography`·`list_fx_sheets`·`preview_choreography`)는 `openwiki/editor-ai-tools.md`. 속도·무게·색조·화면·소리 손잡이(B단계)는 편집기에 칸이 없다.

## 연출 손잡이 · 자동 추천 · 상태 오라 (2026-09-30, B)

- **손잡이(`src/player/retroSkillChoreography.ts`)**: `speed` 는 타임라인 시각 전체를 나눈다(실측 approach 216/131/82ms · 첫 hitstop 720/438/281ms, 배율 0.6/1/1.6). `weight` 는 접근·복귀 속도와 hitstop 을 바꾼다(APPROACH .72/1/1.28, HITSTOP_SCALE 0/1/1.9, RECOVER_SCALE .68/1/1.45 — 접근·복귀는 미리 나눠 전체 시간은 같다). 관측되는 것은 `battle-hit-stop` 시간: light 없음 · normal ≈112ms · heavy ≈211ms. 빗나감·0 피해·회복은 항상 light. `tint` 는 `src/assets/retroChoreographyTints.ts` 9종(fire·ice·thunder·water·wind·earth·holy·dark·poison)의 `grayscale(1) sepia(1) hue-rotate saturate brightness contrast` 필터, 층 tint 가 우선. `screen` 은 shake·flash·dim·cutIn 을 전투 무대에 덧씌운다. 손잡이가 없으면 A1 과 동일(A1 덤프 sha256 `aa31514d…6f0`, 4436개 동일).
- **자동 추천** `src/assets/retroChoreographyRecommend.ts` `recommendRetroChoreography`: 계약·레코드·정확 레시피·`retroChoreographyId` 가 **모두 없는** 스킬의 폴백일 뿐이다(옛 레시피·적 스킬 불변). 속성·타수·범위·계열로 계약 연출과 tint 를 고르고, 런타임·스킬 탭·`upsert_skill` 결과 노트가 같은 함수를 쓴다.
- **상태 오라 `StateRecord.battleAura`** (`src/assets/battleStateAuras.ts`, CSS 전용): `freeze-grey`·`berserk-pulse`·`shield-shimmer`·`wet-drip`·`poison-bubble`·`dark-fog`·`petrify-still`·`regen-sparkle`. 기본 id 맵(state_poison→poison-bubble 등)이 있고 `resolveBattlerAuras` 가 중복을 합쳐 **최대 3개**만 남긴다. `battleFieldDom.syncBattleAura` 가 `data-battle-aura` 와 `.battle-aura-layer > .battle-aura[data-aura]` 를 만든다. CSS `styles/runtime/battle/28-retro-state-aura.css`(피격 깜빡임 중 양보, reduced-motion 존중).
- 증거: `verify-shots/retro-choreo-b/SUMMARY.md`.

## 도트 결과 화면 단순화 · 적 그룹 「전투 뒤」 이벤트 (2026-09-28)

- **도트 결과(기본 메뉴 스킨 pixel, 포켓몬 제외)** 는 첫 화면이 세 창이다: 머리 창(승리 · EXP · 돈 · 전리품 이름, `battle-result-summary`) / 파티 창(걷는 그림 · Lv 전후 · EXP 막대 · LEVEL UP 또는 다음 Lv까지, `battle-result-party-<actorId>`) / 전리품 창(`battle-result-cards`: 소지금 「a → b」, 아이템 「보유 a → b」).
  능력치 24칸을 늘어놓던 레벨 업 창은 없앴다. 확인키 흐름은 **첫 확인 = 보상 전부 공개 → 확인마다 레벨 업한 사람 한 명씩(`battle-result-levelup-<actorId>`, `data-active="true"`) → 다 보면 닫기**다.
  단계는 `battleDom` 의 확인 처리에서 `revealAllResultRows` 다음 `advanceBattleResultLevelUps(panel)` 이 소비한다. 창은 처음부터 DOM 에 있고 모달(`battle-result-levelups`)의 `data-open`/`data-index` 로 켠다.
  공용 보상 행은 그대로 남는다(공개 단계·세기 계약). 경험치·레벨 업 행은 `data-reward-kind` 로 숨긴다 — 파티 창과 레벨 업 창이 대신 말한다.
  그래서 도트 스킨에서 `battle-result-exp-bar` 는 보이지 않는다. QA 는 `battle-result-cards`/`battle-result-party` 를 기다린다.
- **「전투 뒤」 이벤트** `TroopRecord.afterBattle?: { victory?, defeat?, escape? }`(명령 목록). 결과 화면이 닫히고 필드로 돌아온 뒤 결과별로 한 번 돈다. 명령 문맥은 맵 이벤트("map")다.
  - 러너 `src/player/troopAfterBattleRunner.ts` (`runCommands`, `allowNested`). 부르는 곳 세 갈래: `commandBattle.playCommandBattle`(이벤트 전투 처리·병렬 전투), `playSceneMovement.runRandomEncounterBattle`, `playSceneFieldSpawns.runFieldSpawnEventBattle`.
  - 순서: `session.battleResult` 기록 → 적 그룹 「전투 뒤」 → 이 전투를 연 이벤트의 결과 분기(`branchOnResult`)가 이어진다.
  - 게임 오버로 끝나는 패배(canLose=false, 인카운터·심볼 접촉 패배)에는 돌지 않는다. 「졌을 때」 는 패배 허용 이벤트 전투에서만 의미가 있다.
  - 모델·순회 `src/project/troopAfterBattle.ts`(`normalizeTroopAfterBattle`, `troopAfterBattleLists`, `mapTroopAfterBattleLists`). 빈 목록은 키를 만들지 않는다(옛 JSON 바이트 유지).
    명령 목록을 훑는 곳(참조 검증·끊긴 참조 정리·맵 삭제·스위치/변수 이름 바꾸기·사용처·엔딩 도달·lint·명령 색인)은 전투 이벤트 페이지 옆에서 이 목록도 훑는다. 새 순회기를 만들면 같이 넣어라.
  - QA: `inn-battle-pixel` 의 `after-battle`/`after-battle-done` 비트(승리 뒤 대사 + 스위치 `sw_0001`).

## 도트 측면 전투 스킨 retro2003 (2026-09-28)

13번째 스킨. 자료집 → 시스템 → 전투 UI 스타일 「레트로 2003 · 측면 도트 전투 (기본)」(드롭다운 첫 번째), AI `set_project_settings battle.uiStyle: "retro2003"`.
규칙 엔진은 건드리지 않는다 — 표현만이고 `battleFlow: "gauge"` 와 함께 쓰면 시간 게이지 전투가 된다. (2026-10-02 대체: 미설정도 retro2003 — 맨 위 「전투는 전부 도트 측면」 절.) 기존 미설정 문서는 `resolveSkinId(undefined)` / `DEFAULT_BATTLE_SKIN_ID`의 rm2000 호환값을 유지했었다. 새 프로젝트·템플릿의 `defaultSystem(true)`과 새 데모 생성은 retro2003을 명시하며 정규화에서도 생략하지 않는다. v1/v2 이관의 인자 없는 `defaultSystem()`은 스킨을 추가하지 않아 옛 화면을 보존한다
(모션 CSS는 retro2003 스코프, 확장 시트의 정수 배율 규칙은 그 시트를 쓰는 측면 스킨 공통).

- **레지스트리 필드 두 개**(`src/battle/skins/types.ts`): `motionStyle: "retro"` 가 연출을, `scenery: "layered"` 가 겹 배경을 켠다. 다른 스킨이 같은 연출을 원하면 이 값만 붙이면 된다(CSS 스코프는 스킨 id 라 그 CSS 도 넓혀야 한다).
- **창·HUD** `battle-skins/_retro2003.css`: 청색 세로 그라데이션 창 + 2px 각진 베벨, 도트 글꼴(`--runtime-pixel-font`), 얼굴 없이 이름·HP·MP·ATB 줄, 텍스트 명령 목록과 맥동 막대 커서, 위쪽 한 줄 메시지, 대상 선택은 ▼ 손가락 커서. HUD 128px, 무대 상단 inset 48px.
  - **아래 칸 배치 (2026-10-01):** RM2003 원작처럼 **왼쪽 38fr = 적 이름 창, 내 차례엔 같은 칸에 명령 창(z 14)이 덮인다 · 오른쪽 62fr = 파티 상태 창**. 유리 묶음은 연출 단계(intro·acting·impact·result)에 1열을 0 으로 접고 `.battle-enemy-list-panel` 을 끄지만, 이 스킨은 두 열을 고정하고 적 이름 창을 다시 켠다 — 접힌 1열 대신 빈 남색 판이 남던 결함이었다. 적 이름 창은 이름만(HP·막대·타입 배지 숨김), 쓰러진 적은 빠지고 5마리 이상이면 2열. 파티 행은 위에서부터(`align-content: start`), 이름은 배지 앞에서 말줄임. 실측 프로브 `verify-shots/battle-ui-default/probe.mjs --skin retro2003`(출하 player.html, 4인 파티).
  재생 상태 칩은 메시지 창(최대 두 줄) 아래 `top: 84px` 에 둔다 — 52px 에서는 둘째 줄 위에 얹혔다(프레임 실측).
- **배치** `battlerPlacements.ts` `RETRO_SIDEVIEW` (2026-09-28 반전): 적은 **왼쪽**(x 40~136, 한 마리 88, 발 y 128/140, 스킨 분기에서 x 32~150 으로 접음), 아군은 **오른쪽** `(222+24i, 82+18i)` 사선 계단. 걷기 칩 전투 시트는 원래 왼쪽을 보도록 그렸으므로 뒤집지 않는다(옛 `scaleX(-1)` 제거). 확장 아군 시트는 48px 셀을 BATTLE_ASSET_PIXEL_SCALE(2)로 한 번 확대해 96px로 그린다.
  수동 트룹 좌표는 이 스킨에서만 접지 구간으로 접고(`resolveSkinEnemyPosition`), 접은 결과가 뭉치면 트룹 전체를 자동 진형으로 세운다. `battleEnemyFeetRatios.json` 의 retro2003 항목은 아직 rm2003 사본이다 — 감독 실측으로 갱신할 것.
- **걷기 칩 전투 카탈로그** `src/assets/charsetBattlers.ts`: Actor1~4 × characterIndex 0~7 = 32개 `charset-battler-actorN-k`. 그림은 `assets/generated/charset-battlers/actorN-k.png`(144×384), 피커 이름은 `charsetSemantics`의 「걷기 칩 전투 · 이름」이다.
  - `partyFacing: front`에서는 명시한 사용자 시트가 먼저다. 옛 `hero`/`generated-actor-hero-*` 또는 미설정 시트는 걷기 칩+index(미설정 0)로 유도한다. retro2003은 대응 칩이 없어도 옛 AI 영웅 시트를 표시하지 않는다. 다른 스킨은 대응 칩이 없을 때 기존 폴백을 유지한다.
  - 스냅샷의 `characterResourceId`·`characterIndex`는 표시 전용이다. 내보내기도 같은 선택기로 예비 액터까지 유도 시트와 `assets/easyrpg/AUTHORS.md`를 포함한다.
  - 통합 주의: 별도 저작 도구 시드 `src/editor/tools/emptyProject.ts`는 이 작업의 쓰기 범위 밖이라 인자 없는 호출을 유지한다. 이 새 생성 경로도 레트로 기본값을 쓰려면 감독자가 `defaultSystem(true)`로 연결해야 한다. `skyStairGame.ts`의 명시적 rm2000 데모 설정은 그대로다.
  - 기본 6명은 actor1-0, actor2-0, actor3-0, actor4-0, actor1-7(성직자), actor2-3(궁수). 성직자·궁수의 걷기 칩 index도 7·3으로 맞춘다.
  - `battlePose.ts`의 `EXTENDED_POSE_FRAME` 24개는 `scripts/asset-gen/charset-battler/cb_lib.py`의 POSES와 정확히 짝이다. 기존 POSE_FRAME·VICTORY_POSE_FRAME은 보존한다.
  - `data-battler-extended="true"`인 노드는 고해상도 짝·idle 스트립을 쓰지 않는다. pixelated + 정수 배율이며 대기는 CSS 1px 숨쉬기만 한다.
- **진입** 전환 `shatter-2003`(흰 번쩍임 두 번 → 가로 줄무늬가 번갈아 좌우로 미끄러지며 닫힘), `_transitions.css`.
- **겹 배경** `src/assets/battleSceneryCatalog.ts` + `src/player/battleScenery.ts` + `battle/26-battle-scenery.css`.
  - **전투 배경은 하나다**(2026-09-30): 겹 배경이 맡는 전투(`layeredSceneryOwnsBackdrop`, battleFieldDom.ts)에서는 단일 그림을 칠하지 않는다 — 배경 노드 인라인 그림도, 장면 뒤판 `--battle-backdrop-url`(glass 계열 `::before`)도 비운다. 단일 그림 url 은 `data-backdrop-fallback-url` 에만 적고, 네 층을 못 읽었을 때만 깐다. 네 층은 진입 커버 동안 `preloadBattleScenery`(playSceneBattle.ts)로 미리 읽고, 준비돼 있으면 첫 프레임부터 깐다(늦으면 빈 배경에서 페이드인). 옛 결함: 단일 그림(어두운 숲)이 1~2초 보이다 겹 배경(낮 숲)으로 바뀌어 「전투 도중 배경이 바뀐다」 — 녹화 배경 밝기 35→119.
  - **한 행동 = 연출 한 번**(2026-10-01): 타임라인 엔트리에 명령 번호 `actionId`(runtime `beginTimelineAction`, 배우 명령·적 행동 시작마다 +1)가 찍히고, retro 재생기(`planFor`, retroSkillChoreography.ts)는 같은 `actionId`·같은 사용자·같은 스킬 엔트리 전부(대상 여럿 × 타수)를 한 계획으로 묶는다. HP 대가·흡수 회복 엔트리는 `aside: "hpCost" | "drain"` — 계획에 딸리지만 대상·타수로 세지 않고 비트 0ms 로 숫자만 띄운다. 타 시각은 `plannedHitTimes`(n 번째 타 = 연출의 n 번째 hit 이벤트, 대상마다 90ms). `onHit:"each"` 반복 수 = 한 대상이 맞은 횟수. 시퀀서는 재생기가 준 recover 를 그대로 쓴다(400ms 최소 비트 없음). 같은 대상에 쌓이는 숫자는 26px 씩 위로 쌓고 튀지 않는다(`data-stacked`). 옛 결함: 대가 엔트리가 첫 원소라 칼날이 시전자 위에서 터졌고, 다단기는 타마다 연출 전체를 다시 틀었다(대도의 손길 40초 → 5.5초, 플레슈 5번 왕복 → 1번).
  그림: `public/assets/generated/battle-scenery/<plains|forest|cave|snow|desert>/{sky,far,mid,ground}.png`(640×360, sky 만 불투명, 도트 2배 nearest, ≤48색, 알파 0/255).
  재생성: `scripts/asset-gen/gen-battle-scenery.mjs`(원화 source.png·prompts 는 같은 폴더). 리소스 id `battle-scenery-<biome>` 은 배경 피커(`resourceOptions.matchesGeneratedKind` backdrop)에 뜬다.
  - 지형 결정 `resolveSceneryBiome`: 명시 `battle-scenery-*` → 알려진 배경 id 매핑(숲 레퍼런스→forest, 얼음→snow, 모래→desert, 하늘 파노라마·스킨 기본 배경→plains) → 지형 이름 낱말 → 기후 snow → 던전/동굴/실내 타일셋 → plains.
    **모르는 id(사용자가 올린 배경)는 undefined** 를 돌려 그 그림을 그대로 두고 앰비언트만 얹는다.
  - 네 장을 다 읽은 뒤에만 레이어를 붙인다(`data-layers="ready"`). 하나라도 실패하면 기존 단일 배경(`fallback`).
  - 움직임: 구름 120s 흐름, far/mid 시차 흔들림, 카메라 10s 숨쉬기, 지형별 입자 캔버스 한 장(rAF 루프 1개 — 숨김 탭·노드 제거·감속 모드에서 멈춤/해제), 숲·초원 빛줄기, 동굴 비네트, 인트로 시차 슬라이드, 타격 흔들림에 레이어별 시차.
  - 필드 스냅샷 배경(`system.battleBackdrop: "field"`)·onField 전투에서는 켜지 않는다.
  - 내보내기: 스킨이 layered 면 20장 전부(약 1.3MB)를 ZIP 에 싣는다(`webExportAssets.ts`).
- **연출** `src/player/battleRetroMotion.ts` + `battle/27-retro-motion.css`. 루트 `data-battle-motion="retro"`. 공용 `applyActionMotion` 은 이 스킨에서 즉시 돌아간다.
  - 바깥 배틀러 노드의 개별 `translate` 속성이 이동을, 안쪽 스프라이트가 피격 진동(`vibrateStruck`)을 갖는다 — 둘을 같은 요소에 걸면 서로 덮는다.
  - **걸어가서 때리기**: 통상 공격과 `effect.statistic === "attack"` 피해 스킬은 대상 적 바로 앞까지 걷는다. `retroWalk` 가 DOM 사각형으로 거리를 재고(화면 px ÷ `rect.width/offsetWidth` — 무대 배율 위에 필드 zoom 이 한 번 더 걸려 변수 하나로는 1.6배 넘쳤다), 시퀀서 훅 `actorApproachMs`/`actorRecoverMs` 가 비트 길이를 걸음에 맞춘다(0.26px/ms, 420~1100ms). approach 앞부분은 walk_a→b→c→b, 마지막 240ms 에 attack_windup→attack_strike, impact 에서 attack, recover 에서 뛰어 돌아온다(`retro-walk-up`/`retro-return`).
  - **마법별 시전 도트**: 마법(제자리 스킬)은 `castTypeForSkill`(속성 → 이름 낱말 → 효과 종류, 기본 arcane) 로 fire/ice/thunder/heal/dark/arcane/support 중 하나를 고르고, 시전 시트 `charset-battlers/cast/<id>.png`(3단계 × 7종) 의 칸을 cast_charge/raise/release 자리에 그린다. 날아가는 화살·투사체 애니메이션(`isTravellingEffect`)은 이 스킨에서 띄우지 않는다. limitSkill 또는 power≥100은 착탄 때 skill. 아이템은 item, 방어는 defend 유지. 옛 시트는 기존 6포즈 분기를 유지한다.
  - **도트 적 시트** `src/assets/pixelEnemySheets.ts`: 기존 슬라임(`generated-enemy-slime-01`)·박쥐(`generated-enemy-bat-01`)와 아래 추가 8종은 이 스킨에서만 손도트 시트 `assets/generated/pixel-enemies/<name>.png`(48·64·96px 셀 3×3: idle a·b·c / windup·move·attack / recover·hit·dead, 오른쪽 보기)로 그린다. 원본·설명은 `scripts/asset-gen/pixel-enemy/<name>.py`, `tiledata/pixel-enemies/<name>/README.md`. 2026-10-02부터 일반 이미지 소비자는 같은 id의 native idle_a 초상을 쓴다. 옛 통짜 그림은 폐기했다([공용 몬스터 폐기](native-enemy-retirement.md)).
    `<img>` 는 src 를 유지하고 배경으로 칸을 그린다(`data-pixel-sheet`, cell×2 px 상자, 대기는 CSS a→b→c→b 루프). 노드 `data-pixel-enemy`가 모션 7종을 고른다(아래 확장 설명). 근접(통상 공격·공격력 기술)은 `retroEnemyReach` 가 대상 아군까지의 dx/dy 를 재고 시퀀서 훅 `enemyApproachMs`/`enemyRecoverMs` 가 비트를 늘린다. 이동은 Web Animations 의 `translate` 경로(슬라임 두 번 도약, 박쥐 치켜들기→급강하), 칸은 windup→move→attack→recover. 그 밖의 기술은 제자리에서 당겼다 나선다. 피격 hit 칸 380ms, 막타는 hit→dead 칸 뒤 네 번 깜빡여 사라진다. 시트를 못 읽으면 표시를 걷어 원본 그림이 보인다.
    - **프로젝트·스토어 시트:** 번들 id 말고도 `project.assets.uploaded[resourceId].meta.pixelEnemySheet`(공방 저작 시트, 스토어 몬스터 팩 — [에셋 스토어](asset-store.md) 「몬스터 전투 도트 시트」)가 있으면 `projectPixelEnemySheet` 가 그 3×3 시트를 번들보다 먼저 쓴다. 이 시트가 없는 업로드 몬스터는 같은 id 의 번들 시트를 쓰지 않고 번쩍임·흔들림만 한다. 조수·자료집용 판정은 `monsterBattleMotion(project, id)`.
    - **16칸 시트(`grid: "4x4"`, 2026-10-31):** 칸 번호·빠진 칸 계약은 [에셋 스토어](asset-store.md) 「16칸(4×4) 시트」. 노드에 `data-pixel-grid="4x4"`, 배경 400%, 대기 루프 `retro-pixel-enemy-idle-16`. 칸 위치는 `pixelEnemyBackgroundPosition`. 3×3 시트(번들·공방)는 그대로다.
      - 통상 공격: windup → **attack_mid**(근접은 다가가기 끝 82%, 제자리 공격은 다가가기 뒤쪽) → attack (`withAttackMid`).
      - 몬스터 기술: `retroMonsterSkillCellKind` — 공격력 피해는 9칸 그대로, 그 밖(마력 피해·회복·상태)은 windup→**cast_charge**, 방출→**cast_release**, 방어를 올리는 자기 지원 기술(단단해지기)은 방출을 **guard** 로(`retroSkillChoreography` `monsterSheetCell`).
      - 막기: 적은 방어 명령이 없어 `data-battler-guarded`(방어 명령 또는 `runtimeEffects.defenseMultiplier>1` 상태)가 기준이다. 막는 중 맞으면 guard 160ms → hit. 쉬는 칸은 방어 명령 중(`data-battler-defending`)일 때 guard.
      - 빈사: **16칸 시트는 HP≤25%에도 보통 대기 루프를 쓴다(2026-11-08 오너 결정).** weak ↔ idle_b 교대가 깜빡여 보여 `pixelEnemyRestCell`(battleRetroMotion.ts)은 20칸 시트에만 이 교대를 적용한다. 시트 계약의 13번 칸은 남아 있어 기존 16칸 시트도 그대로 유효하다.
      - 등장: `retroBattleIntro` 가 인트로 시작에 적마다 140ms 엇갈려 intro 칸을 520ms(보스 = 쓰러짐 연출 bossSink 는 900ms) 보인다. 감속 모드는 하지 않는다.
    - **20칸 시트(`grid: "5x4"`, 2026-11-09):** 15 move_b · 16 hit_b · 17 attack_b · 18 stunned · 19 enrage 를 더 쓴다. 칸 표·대체·트리거는 [에셋 스토어](asset-store.md) 「20칸(5×4) 시트」. 노드 `data-pixel-grid="5x4"`, 배경 500% 400%. 공통 확장 칸은 `isExtendedPixelGrid`(4×4·5×4)로 판정한다. 20칸 시트의 쉬는 칸 `pixelEnemyRestCell` 우선순위는 guard > stunned > weak > enrage > idle(stunned 는 `data-battler-restricted`, enrage 는 `data-battler-enraged` — `syncEnemyNode`).
  - **손도트 적 8종 추가(2026-09-28, rb-monster):** 기존 슬라임·박쥐에 golem(64px/stomp), dragon(96px/breath), skeleton-archer(shoot), wolf-grey·spider-cave(dash), wisp-blue(float), slime-red(hop), zombie-rot(stomp)를 추가했다(나머지는 48px). 종별 Python 좌표 원본과 README는 `scripts/asset-gen/pixel-enemy/`·`tiledata/pixel-enemies/`, 공통 검토 출력은 `pe_lib.py`. 시트는 3×3, ≤16색, 알파 0/255, 모든 크기에서 같은 정수 2배. `applyPixelEnemySheet`가 인라인 base-width/height=cell×2와 `data-pixel-enemy-cell`을 심고, 로딩 실패 시 원래 치수를 복구한다.
    - `measureEnemyReach`는 적의 앞=cell−6·발=cell−4·부유 중심=cell/2−4로 계산하고 아군 48px 기준은 유지한다. 같은 종 여러 마리의 공격자를 전투 id로 먼저 고른다. 가까워서 dx가 0이어도 근접 모션을 유지한다.
    - stomp는 두 걸음 후 두 팔 내려찍기, dash는 낮은 질주 후 물기, float는 부드러운 접근과 복귀. shoot/breath는 통상 공격이어도 ranged이며 접근·착탄·복귀 전체가 제자리다. 이동 소리는 각각 Earth2/Wind8/Magic2, 방출 소리는 Shot1/Fire1이며 실제 RTP 파일만 쓴다. 방출음은 빗나감의 0ms impact에서도 발생하고 감속 모드에서는 모두 억제한다. 타이머는 기존 비트 세대·씬 수명을 따른다.
    - 시각 수정 두 차례와 종별 `preview.png`·`cycle.gif`·`scale.png`는 `.omo/pixel-enemy-<name>/`에 남긴다. 팔레트·알파·경계·PNG 재로드·GIF 시간축은 생성기가 검사한다. 소스 원본과 배포 PNG는 Git에, 검토 산출물은 세션 로컬에 둔다. `player.html` 임시 fixture로 8종의 approach/impact/recover와 가변 셀 표시·ranged 제자리 경로를 관측했다(최종 pageerror 0). 근거: `.omo/pixel-enemy-review/browser/report.json`, 스크린샷은 착탄 직후 recover가 찍힐 수 있어 칸 순서는 관측 원장을 함께 본다.
  - 명령 입력 중 아군은 +16px에서 idle. 피격은 hit/방어 중 guard_hit, 빗나감은 evade, HP≤25% 대기는 weak. 쓰러짐은 dying→dead(160ms), 표시 원장의 부활은 revive→idle(260ms). 승리 확정(`onResultPending`) 뒤 victory↔victory_b를 260ms마다 교대한다. `data-battle-pose-frame`은 실제 셀 id, `data-battle-pose`는 CSS 의미 포즈다.
  - **2026-09-28 3차 수정(사용자 지적: 공격 대상 부정확·적이 너무 큼·일행이 계속 앉아 있음·배경이 그림 같음)**
    - 대상은 전투 id(`enemy-N`, 노드 testid)로 먼저 찾는다. recordId 로 찾으면 같은 종족 둘 중 첫째에게 걸어가고 넉백도 첫째에게 걸렸다. 가로뿐 아니라 대상 발 높이까지 세로로도 걷는다(`RetroWalk.dy` → `--retro-travel-y`). GIF 도구의 `strike` 계측(맞은 적 = 가장 가까운 적, gapX·feetY)이 잰다.
    - 도트 적 시트는 48px 셀(아군과 같은 크기, 같은 2배 표시 96px 상자, 바닥선 y=44). 64px 셀·128px 상자였던 첫 판은 아군보다 컸다.
    - 빈사 대기 weak 칸(무릎 꿇음)은 쓰지 않는다. 대기·걷기·방어·방어 피격·빈사 칸은 걷기 칩의 곧게 선 몸으로 다시 그렸다(`scripts/asset-gen/charset-battler/art3/actorN.py`, idle 높이 = 걷기 칩 높이).
    - 겹 배경은 AI 원화 축소본을 버리고 PIL 로 직접 찍은 도트(논리 320×180 → 2배, 바이옴당 ≤24색)로 바꿨다. 생성기는 `scripts/asset-gen/pixel-scenery/<biome>.py`. 옛 `gen-battle-scenery.mjs` 는 돌리지 않는다(침식 필터·감색이 도트를 망친다). source.png 는 옛 원화 기록으로만 남는다.
  - **2026-09-28 4차(사용자: "걸어가는 공격이 너무 루즈하다", "적 가로 한 줄 말고 다양한 진형")**
    - 근접 접근은 직업별 4종(`retroApproachStyle`, 직업 id·이름 낱말로 판정, 모르면 dash): **dash** 전사(몸 낮춤 → 잔상 질주 → 미끄러져 벰), **leap** 수호자·기사(웅크림 → 높은 도약 → 내려찍기 + 착지 흙먼지), **blink** 마도사·성직자(빛나며 사라짐 → 대상 앞에 나타남, 돌아갈 때도 순간이동), **flash** 정찰병·궁수·도적(한 번에 파고드는 섬광 + 잔상 4장). 경로는 노드 `translate` 의 Web Animations(`animateMeleeApproach`), 착탄부터는 CSS `retro-thrust`/`retro-return` 에 넘긴다. 접근 비트는 380~700ms(예전 걷기 420~1100ms). 감속 모드·거리 측정 실패는 옛 걷기 키프레임.
    - 적 진형: `RETRO_ENEMY_FORMATIONS`(2 사선·세로 / 3 삼각형·쐐기·세로·사선 / 4 마름모·엇갈림·화살 / 5 십자·쐐기, 6+ 세 줄 엇갈림) 을 구역(x 34~150, 발 y 92~142) 안에 앉힌다. 자동 정렬은 첫 진형. 수동 트룹은 `retroManualFormation` 이 저작 좌표의 모양(세로 폭 ≥ 20)을 구역에 맞춰 줄여 살리고, 한 줄이거나 뭉치면 좌표 해시로 진형 후보 하나를 고른다(같은 트룹은 늘 같은 진형). 예전에는 y 를 118~140 으로 눌러 모든 트룹이 가로 한 줄이었다.
    - 효과음: 휘두름(`attack-swing`, 착탄 160ms 전)·타격·급소·빗나감·회복·쓰러짐·방어는 기존 `battleJuice` 경로 그대로다. 이 스킨이 더하는 이동음은 `battleRetroMotion` 의 `MOTION_SE`(EasyRPG RTP 샘플, 디코드 캐시 `battleSeSamples`, 마운트 때 미리 적재): 질주 Wind8 · 도약 Move + 착지 Earth2 · 순간이동 Teleport2(돌아갈 때도) · 섬광 Flash1 · 슬라임 도약마다 Move · 박쥐 급강하 Wind8. 날아가는 투사체 애니메이션을 띄우지 않는 기술(화살·독침 등)은 그 애니메이션의 소리도 빠지므로, 시전 도트가 방출하는 순간 종류별 방출음(fire Fire1 · ice Ice1 · thunder Flash3 · heal Holy2 · dark Darkness3 · arcane Magic2 · support Buff)을 낸다. 자기 애니메이션이 화면에 뜨는 기술은 그 소리가 이미 울리므로 겹치지 않는다. 감속 모드에서는 이동음을 내지 않는다.
  - 도트 시트가 없는 적: windup 비트에 흰 실루엣 두 번 번쩍, impact 에 10px 튐. 격파는 붉게 물들며 가로줄로 지워지는 500ms 소멸이 기존 파편·분해를 대신한다. 피해 숫자는 도트 글꼴(회복 초록, 급소 노랑)로 튀었다 한 번 튕긴다.
  - 시퀀서의 onTimelineEntry가 소비 중인 엔트리를 모션에 넘긴다. 마지막 결과 스냅샷은 이미 다음 행동일 수 있다. 칸 타이머는 scheduleBattleTimer로 장면 수명을 따르며, 비트 세대로 오래된 콜백을 버리고 배속을 반영한 실제 비트 길이 안에서만 움직인다.
  - 감속 모드: 걷기·점프·번쩍임·승리 교대를 끄고 비트별 대표 칸만 남긴다.
- **검증 경로** `node scripts/runtime-qa.mjs --scenario retro2003`(진입·명령·공격·자동 전투 승리, 픽스처는 데모 v3 를 retro2003 + gauge 로 가공해 실행 때 만든다)
  와 `node scripts/qa/runtime/retro2003-frames.probe.mjs`(아군 공격·적 공격·승리 구간을 목표 100ms 간격 16장 + DOM 계측 JSON + 콘택트 시트, `verify-shots/runtime-qa/retro2003-frames/`).
  `pose-events.json`은 MutationObserver로 실제 칸 변화를 기록해 120ms 비트 안의 칸들이 PNG 사이에 빠지는 것을 보완한다.
  2026-09-28 cb-runtime 워크트리: 타입 검사 1회 exit 0, QA 1회 7비트·프레임 프로브 2회 각 12판정 통과, 런타임 오류 0. 기준선 그림으로 걷기 순서·공격 순서·승리 교대·아군 왼쪽·HUD 위 발 위치를 확인했다. 1024×768에서 셀 DOM 실측 144px = 논리96px×무대1.5, 그림은 pixelated·행렬 scaleX(-1)이다. 실제 PNG 간격은 부하에 따라 약 120~350ms였으며 정밀 순서는 pose-events를 함께 본다. 스킬 영창과 0 피해의 guard_hit→defend 복귀도 원장·프레임에 찍혔지만 아이템·빈사·KO·부활·감속 모드는 이 시나리오의 실플레이 범위 밖이다.
  프로브는 키보드로만 입력한다 — 명령 버튼은 포인터를 통과시켜 `click()` 이 30초 뒤 실패한다(실측).
  GIF: `node scripts/qa/runtime/retro2003-gif.mjs --fps 10 --width 520` → `verify-shots/runtime-qa/retro2003-gif/` 의 battle·attack·defend·magic·magic-2·enemy-slime·enemy-bat·victory. 녹화 사본은 번들 `charset-battler-*` id 를 그대로 쓴다(업로드 사본이면 확장 칸·시전 시트가 꺼진다) 그리고 슬라임·박쥐는 통상 공격만 한다.

### 스킬별 도트 연출 (2026-09-28)

`src/player/retroSkillChoreography.ts`의 `RETRO_SKILL_RECIPES`가 아군 스킬의 접근·포즈 순서·길이·도트·방출음을 소유한다.
기본 id 우선, 없으면 속성 → 이름 낱말 → 효과 종류로 추정한다. 타임라인은 현재 skillId 없이 skillName만 전달하므로
동명이인 기술이 여러 개면 기존 연출로 돌아간다. 통상 공격·아이템·적의 동작은 기존 경로다.

| 스킬 id (`skill_` 접두사) | 동작 / 대상 도트 | RTP 방출음 |
|---|---|---|
| sword_slash | 질주 → 3연속 베기, 두 작은 궤적 → 마지막 큰 궤적·흔들림 | Attack2 |
| focus | 제자리 skill, 노란 기 두 번 맥동·상승 화살표 | Buff |
| arcane_bolt | 지팡이 쪽 빛 구체 충전 → 대상 별 파편 | Magic2 |
| heal | 초록 기둥·상승 반짝이 | Holy2 |
| sleep_mist / weaken | 분홍 안개·Z / 보라 안개·하강 화살표, 짧은 암전 | Sleep / Darkness3 |
| poison_sting | 섬광 접근·2회 찌르기 → 독 방울 | Poison |
| fire / ice / thunder | 불기둥 / 얼음 결정 / 하늘 번개 | Fire1 / Ice1 / Flash3 |
| earth / wind / dark | 솟는 바위·흔들림 / 교차 바람 칼날 / 수축 구체·암전 | Earth2 / Wind8 / Darkness3 |
| holy / water / leaf / throwing_knife | 빛 십자 / 물기둥 / 회전 잎 / 제자리 단검 투척 | Holy3 / Wave1 / Wind8 / Shot1 |

- 그림은 PIL 좌표 저작(`scripts/asset-gen/pixel-fx/<name>.py` + `fx_lib.py`),
  `public/assets/generated/pixel-fx/*.png`의 64px × 8칸 가로 스트립이다. 종당 불투명 5색 + 투명, 알파 0/255,
  DOM은 128px(2배)·pixelated. 작은 PNG를 정적 `new URL(..., import.meta.url)`로 참조해 player 빌드 자산 그래프에 포함한다.
- `actorApproachMs`/`actorRecoverMs` 훅은 레시피 길이를 먼저 반환한다. 동작 비트의 배속·행동 무게를 적용한 실제 길이로
  포즈와 도트 프레임을 예약한다. 착탄에서 방출음 1회, 복귀 비트 안에서 잔광까지 끝낸다. 검격의 3타는 **표현**이며 피해 횟수는 바꾸지 않는다.
- 레시피가 있는 아군 스킬만 기존 `onEntryAnimation` 층과 그 타이밍 SE, 명령 확정 시 일반 휘두름음을 생략한다.
  이동음·피해 피드백은 각각 기존 사건이다. 도트는 대상 위 별도 형제 노드에 얹어 피격 filter와 opacity를 상속하지 않는다.
- `scheduleBattleTimer`·연결 여부·현재 엔트리로 수명을 제한하고, 다음 엔트리/모션 종료 때 노드를 제거한다.
  감속 모드는 대표 3번 칸 하나만 표시하며 충전·연속 궤적·화면 효과를 생략한다.
- 녹화: `node scripts/qa/runtime/retro2003-skills-gif.mjs --out .omo/retro-skills/pass-2`.
  현재 기본 DB를 녹화 사본에만 합쳐 파티 전원에게 대상 17개 기술·충분한 MP를 준다. 실제 player.html에 키보드로 입력하며
  우하단의 작은 QA 전용 색 표식을 영상에서 판독해 `skill-<id>.gif`를 자른다(영상 끝 시각 추정은 다음 스킬이 섞였음).
  `--reduced`, `--skills sword_slash,heal,fire`로 같은 경로를 제한해 볼 수 있다. 원본 프로젝트/정본 저장소는 수정하지 않는다.
- 이 작업의 출하 player 녹화: 일반 17/17, 감속 대표 6/6, 브라우저 오류 0. 실제 포즈 검격 3회·독침 2회,
  스킬당 캐시 RTP 방출 1회·기존 애니메이션 층 중복 0·종료 후 잔류 도트 0을 DOM 계측으로 확인했다.
  GIF를 PIL로 추출해 여러 차례 직접 검토했고 최종 미리보기는 `.omo/retro-skills/final/preview-*.png`,
  감속은 `.omo/retro-skills/reduced/preview-*.png`다(세션 로컬 증거).

### 직업 스킬 48종 (2026-09-28, sk-rt)

계약 `src/assets/retroClassSkills.ts`(읽기 전용, id·레이어 키·칸 규격)의 48개를 기본 DB 와 런타임이 함께 쓴다.

- **기본 DB** `src/project/defaults/retroClassSkillRecords.ts`: 계약 순서대로 SkillRecord 48개. 기존 규칙 필드만 쓴다(위력·MP·scope·damage/healing/support/steal·속성·상태 효과·급소율).
  부활(`skill_cleric_revive`)은 healing + `state_death` 해제라 `runtime.commandRevives` 가 쓰러진 아군을 대상으로 연다. 훔치기는 `effect.kind: steal`.
  도발·반격 태세·연막처럼 규칙에 없는 뜻은 가장 가까운 상태(방어 상승·공격 상승·공격 하락)로 대신한다. `defaultSkillRecords` 끝에 붙고,
  `defaultClassRecords` 가 계약 레벨(1~22)로 직업 learnedSkills/skillIds 에 덧붙인다(기존 스킬 유지).
  **기존 프로젝트 보강 경로는 없다** — 스킬·직업은 저작 데이터라 로드 복구(`loadRepair`)가 일반 보충을 금지한다. 기존 프로젝트에 넣으려면 감독 판단으로 별도 ensure 를 만들어야 한다.
- **재생** `retroSkillChoreography.ts` 의 직업 스킬 절: 편집기 스킬 탭과 같은 순수 타임라인 `src/battle/retroSkillTimeline.ts` 의 `retroClassSkillTimeline(contract, { side })` 사건을
  `scheduleBattleTimer` 로 시간순 재생한다. 대상 편은 레코드 scope(`retroSideForScope`)가 정본이다.
  - 레이어: user = 시전자 몸(따라감), target = 주 대상, allTargets = scope 편 전원, allAllies = 아군 전원, screen = 무대 한가운데, projectile = 손 → 대상(낙하는 위에서, 궤적은 몸에서) Web Animations 이동 + 루프 칸.
  - **칸 상자·이동 = 칸 한 변 × 2**(32→64px, 64→128px, 128→256px, `classFrame`). 옛 17종의 `frame()` 도 같은 규칙(64×2)으로 적었다.
  - 동작: 타임라인의 pose/move/hide 사건이 `data-retro-frame`·노드 translate 를 소유한다(place = home/front/center/above 를 재생 시작 때 DOM 으로 잰다). flip 은 `.retro-skill-flip`(회전베기·쌍검 좌우 교대). finisher 는 dim 막 → 컷인 띠(시전자 도트 2배) → screen 레이어 → flash + 흔들림.
  - 전체기는 대상마다 타임라인 엔트리가 따로 온다. 첫 엔트리 approach 에서 한 번 재생하고, `actorApproachMs`/`actorRecoverMs` 훅(`retroClassSkillBeatMs`)이 첫 엔트리 = 첫 착탄까지, 이후 = 착탄 간격, 마지막 = 연출 끝까지로 비트를 준다(무게 배율을 미리 나눠 둔다). 재생기는 자기 시계로 끝나며 엔트리 사이 정리(`retroActionMotion`)는 `data-retro-class-skill` 배우를 건드리지 않는다.
  - 시계 = 실제 approach 길이 ÷ 계획 첫 착탄 → 배속이 같이 걸린다. 감속 모드는 대표 시각(`representativeMs`) 한 장만.
  - 훔치기는 결과가 special 엔트리 하나라 비트가 없다 — battleDom 이 확정한 skillId 를 기억했다가 그 special 엔트리에서 `startRetroSpecialSkill`.
  - 소리: 타임라인의 sound 사건만 울린다(EasyRPG RTP 실파일). 기존 전투 애니메이션 층은 `hasRetroChoreography` 로, 휘두름음은 `emitSwingJuice` 에서 끈다. `retroSkillRecipe` 는 계약 id 에 옛 레시피를 붙이지 않는다.
  - 시트 URL 은 `new URL(`../../public/assets/generated/pixel-fx/${key}.png`, import.meta.url)` — Vite 가 폴더 전체를 player 자산 그래프에 넣는다.
- **녹화** `node scripts/qa/runtime/retro2003-skills-gif.mjs --out .omo/retro-skills/pass-N`(기본 `--set class` 48종, `--set legacy` 옛 17종, `--skills a,b` 제한).
  녹화 사본만 고친다: 현재 기본 DB 스킬·상태·직업 습득표를 합치고 레벨 22·MP 999·적 HP 99999·훔칠 아이템. 두 조(주인공·수호자·마도사·정찰병 / 성직자·궁수·쓰러진 주인공)로 실제 player.html(`?e2eVitals=1`)에 키보드 입력.
  스킬마다 우하단 마젠타 표식을 켜고 끈 구간으로 `skill-<id>.gif` 를 자른다. 스킬별로 보인 레이어 키·노드 수·소리 사건·칸 이동값(−size×2×index)을 검사해 `SUMMARY.md` 표로 남긴다.
  표식은 스킬마다 마젠타·청록을 번갈아 쓴다(한 색이면 이어지는 두 스킬의 짧은 꺼짐이 영상에서 사라져 구간이 합쳐졌다).
- 이 작업의 출하 player 녹화: 48/48 녹화, 계약 레이어 누락 0, 칸 이동값 불일치 0, 잔류 노드 0, 기존 애니메이션 층 0, 브라우저 오류 0
  (`verify-shots/runtime-qa/retro2003-skills/SUMMARY.md`, 미리보기 `.omo/retro-skills/final/review/`). GIF 직접 검토로 두 가지를 고쳤다 —
  필살기 컷인 띠에 시전자가 안 보임(복제 스프라이트가 클래스 크기를 잃음 → 인라인 크기·시트), 그림자 습격이 적 **앞**에 나타남(blink-strike 는 등 뒤·좌우 반전).
  감속 모드 녹화는 이번에 돌리지 않았다.

### 확장: 새 주인공 6명·스킬 48개·몬스터 30종 (2026-09-28, mx-rt)

계약 두 파일(읽기 전용) `src/assets/retroClassSkills.ts`(뒤쪽 48개)·`src/assets/retroMonsterPlan.ts`(30종)을 게임 데이터와 연출에 붙였다.

- **직업 6개** `defaultDatabaseClassRecords.ts` `retroExtensionClass`: 사무라이·무도가 striker, 닌자·음유시인 agile, 드루이드·마녀 caster 곡선. 레벨 1 은 통상 공격만, 직업 기술은 계약 레벨(1~22)로 기존 습득표 루프가 붙인다. 장비 허용은 무기 레코드를 건드리지 않고 직업 `equipmentPermissions.equipmentIds`(`*_EQUIPMENT_IDS`)로 연다.
- **배우 6명** `defaultDatabasePartyRecords.ts` `retroExtensionActors`: **예비 배우**(성직자·궁수와 같은 자리, `STARTER_ACTOR_IDS` 불변). 걷기 칩 사무라이 actor3#0 · 닌자 actor3#2 · 무도가 actor3#5 · 음유시인 actor3#6 · 드루이드 actor3#4 · 마녀 actor4#7, 얼굴은 `pairedFace(칩, index)`(검토 대응표).
  사무라이만 전투 시트가 `charset-battler-actor3-0-samurai`다. 같은 걷기 칩의 `actor3-0` 은 마도사 시트라서 `charsetBattlers.ts` 에 직업 전용 항목(`CLASS_BATTLERS`)으로 등록했다. 자동 대응 `charsetBattlerForCharacter` 는 이 항목을 고르지 않는다 — 배우가 명시한다.
- **스킬 48개** `retroClassSkillRecords.ts` SEEDS 뒤쪽. 규칙 엔진에 없는 뜻은 가장 가까운 상태로 대신한다:

| 스킬 | 계약의 뜻 | 대신한 규칙 |
|---|---|---|
| 심안 | 회피·급소율 상승 | 민첩 상승 + 공격 상승 |
| 변신술(통나무) | 공격 회피 | 민첩 상승 + 방어 상승 |
| 분신술 | 분신 셋이 동시에 벤다 | 단일 고위력 공격기(분신은 연출) |
| 곰 변신 | 곰의 영혼을 입고 할퀸다 | 공격력 할퀴기(변신은 연출) |
| 개구리 변신 | 적을 개구리로 | 공격 하락 + 침묵 |
| 불협화음 | 혼란 | 공격 하락 + 방어 하락(기본 DB 에 혼란 없음) |
| 생명 흡수 | 적 HP 를 빨아 회복 | 어둠 피해만(흡수 회복 규칙 없음) |
| 거울 장막 | 마법 반사 | 방어 상승 |
| 가시 덩굴·대지의 속박 | 옭아맴 | 민첩 하락 |
| 명상 | 호흡 회복 | 자기 회복 + 재생 |
| 세계수의 분노 | 적 피해 + 아군 치유 | 적 전체 피해만(한 기술 두 편 효과 없음) |

- **연출** 기존 재생기가 계약만 보고 48개를 모두 재생한다(레이어 누락 0, 타임라인 검사 `.omo/mx-rt/timeline-audit.ts`). 보강한 것:
  - `retroSkillTimeline.ts` `EXTENSION_CAST`·`EXTENSION_SOUND`: 확장 레이어 키의 시전 종류와 착탄음(EasyRPG RTP 실파일만 — 전부 존재 확인). 없던 때는 "chi_burst"(burst)·"불협화음"(불) 같은 낱말 우연으로 불 시전이 잡히고 거의 모든 착탄음이 Magic2 였다.
  - 투사체 모양: 수리검 3연발, 쿠나이는 위에서 낙하 3발, 독침은 짧게.
  - **128px 대상 층**(`target`/`allTargets` + frame 128: 낙하참·브레이브 블레이드·파산장·용권 멸살 착탄)은 화면 상자 = 칸 × 1(128px), 바닥 = 발 아래 24px(`retroClassFxBox`, 편집기 footPad 와 같음). 칸 × 2(256px)면 적보다 2.7배 컸다(qa 실측). 칸 이동은 노드의 `data-fx-box` 를 따른다. screen 128 은 2배 그대로.
- **접근 방식** `retroApproachStyle`: 무도가 dash(blink 줄의 monk 낱말보다 먼저), 사무라이·음유시인·드루이드·마녀 blink, 닌자 flash.
- **몬스터 30종** 시트 등록은 편집기 에이전트 커밋(c01ad71aa)을 그대로 받았다. 적 레코드는 `generatedEnemyRecords` 에 이미 있다.
  - 적·아군 몸 비율(앞 cell−12 · 뒤 12 · 발 cell−4)을 셀 크기로 나눈다(`retroWalk`·스킬 무대 `measurePlaces`·`placeOnBody`). 48 고정이던 때는 64·96 셀 적에게 걸어가는 자리와 이펙트 발 위치가 어긋났다.
  - 식충 식물은 stomp 칸이지만 제자리 덩굴 채찍이라 `ROOTED_PIXEL_ENEMIES` 로 다가가지 않는다(제자리 분기).
  - 크기: 64셀 리치·철 골렘은 아군의 약 1.8~1.9배, 96셀 트롤 2.6·미노타우로스 3.2·마왕 3.4배다. 2배 정수 배율 규칙을 지키려고 **표시 배율은 바꾸지 않았다** — 줄이려면 그림을 다시 찍는다.
- **녹화**
  - 스킬: `node scripts/qa/runtime/retro2003-skills-gif.mjs --set new`(확장 48) · `--set old`(기존 48) · 기본 `class`(96). 확장 배우·직업·장비는 기본 DB 에서 녹화 사본에 합치고, 조 (사무라이·닌자·무도가)·(음유시인·드루이드·마녀)로 찍는다.
  - 몬스터: `node scripts/qa/runtime/retro2003-monsters-gif.mjs [--monsters a,b]` → `monster-<slug>.gif`·`SUMMARY.md`. `PIXEL_ENEMY_SHEETS` 140종마다 한 마리 트룹을 녹화 사본에 만들고, 전투 이벤트를 `troopSource: variable`(숫자 = troops 1부터 번호, 기존 `__oprnDebug.setVariable`)로 바꿔 말을 건다. 적은 통상 공격만·민첩 999, 전투마다 player.html 을 다시 연다. 시트 PNG 가 없으면 건너뛰고 적는다.
    기본 DB 적 행을 데모 사본에 옮길 때 사본에 없는 참조(speciesId·드롭·훔치기)는 걷는다 — 두면 로드 검증에서 타이틀이 안 뜬다(실측).
  - 이 작업 결과: 몬스터 40/40 통과(칸 순서·셀·모션·시트 적용 계측), 미리보기 `.omo/retro-monsters/all/preview-big.png`(식충 식물 제자리 수정 전 녹화).
    확장 스킬 48/48 통과(레이어 누락·칸 이동·상자 크기 불일치·잔류 노드 0, 브라우저 오류 0), 미리보기 `.omo/retro-skills/new-1/preview.png`.
    128px 대상 층 넷(낙하참·브레이브 블레이드·파산장·용권 멸살)은 녹화에서 128px 상자로 대상 몸 크기와 비슷함을 확인(`.omo/retro-skills/big-target/preview.png`). 감속 모드는 돌리지 않았다.

### 몬스터 스킬 42종 (2026-09-28, mrt)

계약 `src/assets/retroMonsterSkills.ts`(읽기 전용)의 42개를 기본 DB 와 retro2003 적 연출에 붙였다. 사용자 요구: 「고위급으로 갈수록 다양한 스킬」.

- **레코드** `src/project/defaults/retroMonsterSkillRecords.ts`: 계약 순서대로 SkillRecord 42개, `defaultSkillRecords` 끝(직업 스킬 뒤). 기존 필드만(위력·MP 2~8·scope·damage/support·속성·상태). scope 는 계약 effect(debuff 단일·debuffAll/damageAll 아군 전체·buffSelf 자기·buffAllies 몬스터 편 전체). 흡혈·소환 같은 규칙 없는 뜻은 표현만.
  위력은 스킬 피해 = power + 스탯/2 − 방어/2 라 **power 가 적 attack 보다 작으면 통상 공격보다 약하다** — 단일 피해기 ≈ 쓰는 적 레벨대 attack × 1.1, 상태 얹은 단일기 × 0.8, 전체기 × 0.6~0.7(산성 침 40 → 암흑의 심판 220).
- **적 행동** `withRetroMonsterSkills`: `defaultBattleRecords` 가 적 목록 끝에서 덮는다. 도트 시트(PIXEL_ENEMY_SHEETS, slug = 경로 파일명)가 있고 계약 목록이 있는 41행(기본 6 + 생성 35, 슬라임·박쥐 등 같은 시트 공유 포함)만 바뀐다. 앵커 `skill_attack`(7) + 유료 스킬 8, 필살기(미궁의 광란 4턴·암흑의 심판 3턴)는 **MP 0** turn 버스트 9 — 유료 always 스킬이 MP 를 먼저 말리면 turn 항목도 점수 계산 전에 걸러지기 때문이다(상태·속성이 있어 "평범한 무료기"로 분류되지 않는다).
  `generatedEnemyRecords()` 는 그대로 아키타입 출력이다 — `test/enemyActionArchetypes.test.ts` 가 그 출력을 서명으로 역판정한다. 106마리 전원 검사(행동 ≥2·MP 0 ≥1·정체성 데미지기 > 평범 무료기·정령 속성 7종·보스 속성)는 스크립트로 확인해 위반 0(vitest 는 돌리지 않았다). 식충 식물은 계약 목록에 속성기가 없어 덩굴 채찍에 earth 를 붙였다. 보스 maxMp 40 은 기존 값 그대로.
  기존 프로젝트 보강 경로는 없다(직업 스킬과 같은 이유 — 저작 데이터).
- **타임라인** `retroSkillTimeline.ts` `retroMonsterSkillTimeline(skill)`: 편은 시전자 기준(enemies = 아군 파티). 포즈 사건은 확장 포즈 이름이고 `retroMonsterCellForPose` 가 도트 시트 칸으로 옮긴다(windup·move·skill·recover — 타격·방출 순간은 `skill`). `pixelEnemyFrame(sheet, cell)` 이 칸을 시트 자리로 바꾼다: `skillCell: true` 시트((0,2) 칸에 독·빛·음파·거미줄·불·물결·화살·붕대·얼음·주술·찌르기 같은 스킬 자세를 그렸다 — 사마귀·전갈·독사·벌·흡혈박쥐·부유하는 눈·멧돼지·하피·동굴거미, 2차 슬라임·붉은 슬라임·썩은 좀비·지옥 사냥개·해골 궁수·붕대 미라·불의 정령·물의 정령·창백한 유령·고블린 정찰병, 3차 박쥐·불곰·바위 게·푸른 도깨비불·골렘·서리 리치·이빨 미믹·오크 전사·오크 주술사·복면 산적, 4차 회색 늑대·식인 식물·해골 기사·강철 골렘·살아있는 갑옷·창 도마뱀인간·돌 가고일·미궁 미노타우로스·동굴 트롤(96 칸 거구는 초상도 96), 5차 고대 드래곤·마왕(96, 불길·암흑 불꽃 방출 자세), 6차 바람·대지·빛·어둠의 정령·실프·운디네(회오리·바위 솟음·빛 십자·그림자 팔·바람 구슬·해일 자세), 7차 불·물의 정령 재작화·붉은·푸른·뼈 드래곤(96)·타락한 기사·타락천사·자수정 골렘·심해 오징어·뿔 마수(96)(불길·물기둥·화염·번개빛·저주 숨결·검은 기운·성광 기둥·자수정 가시·먹물·땅 가르기 자세), 8차 과부 거미·뿔 딱정벌레·화염 지네·가루 나방·모래 지렁이·병정개미·다이어울프·검치호랑이·거대 쥐·매(진홍 독액·독가루·불 독액·독 비늘가루·독 모래·개미산·세 줄 할퀴기·바람 칼날 자세, 네발 짐승은 회색 늑대 뼈대 재사용), 10차 푸른·초록·금관·왕실 모자·은빛·큐브 슬라임·산성·먹보라 우즈·뼈 몽둥이 해골·좀비(물방울 포·잎날·젤리 파도·독 방울 비·강철 가시·점액 삼키기·산성 분사·먹물 늪 가시 촉수·뼈 조각 회오리·땅에서 솟는 손 자세, 슬라임 계열 공용 칠하기 `jelly_rig.py`), 11차 푸른 망령·구울·무덤 구울·밴시·스펙터·레이스·복수자·뼈 뱀·고블린 장사·갈색 오크(혼불·굶주림 포효·무덤 흙·통곡 음파·저주 사슬·초승달 칼바람·원한 불길·뼈 가시·땅 울리기·전투 함성 자세, 떠 있는 망토 공용 윤곽 `cloak_rig.py`), 12차 줄무늬 고양이·그림자 고양이·은회색 큰 늑대·불꽃 강아지(냥냥 펀치·그림자 발톱·달 울음·불꽃 짖기 자세, 회색 늑대 뼈대 위 고양이·강아지 머리와 다리를 새로 그림), 13차 초록 코브라·점토 항아리 골렘·꼽추 바위 골렘·돌판 유인원·꼬마 악마·광부 코볼트·누런 오거(96)·낭상엽 식충 식물·보라 후드 마법사·붉은 외투 허수아비(독 뿜기·진흙 가시·바위 던지기·가슴 두드리기·장난 불꽃·땅 파헤치기·대지 내려찍기·소화액 분사·비전 화살·까마귀 떼 자세), 14차 갈색 말·흰 유니콘·청회색 하피·흰 머리 거대 독수리·켄타우로스(96)·숲사슴·큰뿔 산양·잭 오 랜턴·실 인형·갓파(앞발 구르기·성광 빛줄기·깃털 폭풍·폭풍 날갯짓·바람 쐐기 창·숲의 부름·바위 박치기·도깨비불·저주의 실·물대포 자세, 발굽 짐승 공용 뼈대 `ungulate_rig.py`), 15차 꼬치형 이빨물고기·피라냐·번개장어·붉은 갯바위 게·낮은 지네·남청 전갈·마른 잎 사마귀·분홍 기생충·목지느러미 도롱뇽·여섯 다리 육상 상어(물보라 돌진·광란 물어뜯기·방전·거품 포·독 집게·독침 사격·위협 날개·알 뿌리기·물안개 숨·땅속 지느러미 자세), 16차 청록 새끼용·갈색 그리핀(96)·불새(96)·녹색 삼두룡(96)·보라 와이번(96)·비늘 코카트리스·청회색 동굴 박쥐·보라 가시 거미·풀잎 여우·불꽃 도롱뇽(아기 불꽃·바람 칼날 날갯짓·환생의 불길·세 갈래 독 숨결·독침 강하·석화 시선·초음파·가시 사격·잎새 폭풍·화염 숨 자세, 날개 팔 와이번과 세 목 삼두룡은 `dragon_rig.py` 부위만 빌려 새 체형), 17차 우파루파 물 정령·뼈 무더기·카벙클·나뭇잎 정령·푸른 해룡·번개 정령·연보라 가면 정령·부유 검·잎날개 요정·적갈색 말벌·나무 토템(물방울 포·뼈 조각 비·보석 광선·뿌리 창·물줄기·번개·혼불·유령 칼·바람 칼날·독 바늘·저주 빛줄기 자세), 18차 룬 둘러싼 부유 조각돌(조각을 펼치고 핵이 맥동해 룬 파편을 쏘는 자세 — 이로써 140종 전부; 2차 다시 그리기는 결정 핵 + 줄기 없이 자유롭게 도는 석판 조각이라 `run(..., idle_islands=6)` 으로 이 종만 대기 칸 여러 덩어리를 허용한다 — 10px 미만 떨어진 점은 여전히 막힌다), 생성기 `scripts/content/monsters/redraw_<slug>.py` + 공용 `pixel_lib.py`·사람형 뼈대 `humanoid_rig.py`·정령 뼈대 `elemental_rig.py`·네발 용 뼈대 `dragon_rig.py`)는 `skill` → (0,2), 통상 공격 복귀 `recover` → move 칸. 그 밖 시트는 `skill` → attack 칸. lunge 는 움츠림 90ms → 질주 130ms(아군 파고들기와 같은 속도) → 착탄 → 150ms 튕겨 복귀, cast 는 충전 520ms, breath 는 skill 칸 유지, stomp 는 흔들림, buff 는 몸 위 오라와 함께 오라가 터지는 순간 skill 칸(편집기 `monsterSkillTimeline` 도 같다), finisher 는 dim → 긴 windup → 섬광 → 화면 층 + 흔들림. 여운 300ms(필살기 520). 착탄음은 `MONSTER_SOUND`(RTP 실파일만).
- **재생** `retroSkillChoreography.ts`: 직업 스킬 재생기를 그대로 쓴다(`ClassPlan.monster`). 엔트리 판정은 `side === "enemy"`·`commandKind === "enemySkill"` + skill_mon_* 이름. **「독침」「연막탄」은 아군 스킬과 이름이 같아** 이름 조회를 편별로 나눴다(아군 쪽은 skill_mon_* 를 후보에서 뺀다).
  편 → 노드는 `casterSideNodes`(몬스터가 시전하면 allTargets = 아군 전원, allAllies = 살아 있는 적). 몬스터 자리 `measureMonsterPlaces` 는 `measureEnemyReach` 와 같은 몸 비율, 식충 식물은 제자리. 투사체는 몬스터 입(셀 앞 75%)에서 왼→오. user/allAllies 층은 96셀 거구에서 칸 × 4, 그 밖 × 2.
  비트: `battleDom` 의 `enemyApproachMs`/`enemyRecoverMs` 가 `retroClassSkillBeatMs` 를 먼저 본다(첫 착탄·대상별 간격·남은 연출). CSS 는 재생 중 적 노드의 비트 키프레임을 끄고, 편이 뒤집힌 피격/축복 필터를 더했다.
- **녹화** `node scripts/qa/runtime/retro2003-monster-skills-gif.mjs [--skills acid_spit,dark_judgment] [--out DIR]` → `mskill-<id>.gif`·`SUMMARY.md`. 스킬마다 대표 몬스터(그 스킬을 가진 첫 slug) 한 마리 트룹, 녹화 사본에서 actions = 그 스킬 하나·MP 999, 아군 셋. 판정: 재생기 시작·windup/skill 칸·계약 레이어 전부 표시·기존 애니메이션 층 0·필살기 dim. PNG 가 없는 레이어는 missing 열에 적는다.

### 2차 로스터 통합 — 걷기 칩 전부 직업·스킬, 몬스터도 파티원 (2026-09-29)

사용자 요구: 「몬스터도 파티가 될 수 있는 자유도」. 계약 `src/assets/retroRoster.ts`(101직업, 읽기 전용) + 묶음 `src/assets/retroRosterSkills/<batch>.ts`(13개, 아트 에이전트 소유, 합본 `index.ts` 의 `RETRO_ROSTER_SKILLS`·`RETRO_PARTY_PIXEL_SHEETS`).
묶음이 비어 있어도 파이프라인은 돈다 — 그 직업은 스킬 없이 들어간다.

- **마도사 칩 이전** actor3-0 → actor1-5(`charset-battler-actor1-5`, 무기 지팡이 확인). 편집기 무대 폴백 표(`databaseSkillRetroStage.ts` FALLBACK_BATTLERS)도 같다.
- **People 전투 시트** `charsetBattlers.ts` 가 people1~5 40칸(`charset-battler-people<N>-<i>`)을 등록한다. PNG 가 아직 없으면 기존 폴백.
- **레코드 생성기** `src/project/defaults/retroRosterRecords.ts`: 직업(`rosterParameterCurves(role)`, 습득표 = 스킬 level), 예비 배우 `actor_<key>`(이름 = 직업 이름, 시작 파티 불변),
  스킬(`deriveRosterSkillSeed` — motion·설명 낱말로 scope·위력·MP·속성·상태를 유도, 800개를 손으로 쓰지 않는다). 기본 DB 의 classes·actors·skills 끝에 붙는다.
- **공용 조회** `retroSkillCatalog.ts` 의 `retroClassSkill(id)` 가 기존 96 + 로스터를 함께 본다(런타임·편집기 한 곳). 통상 공격 접근 `retroApproachStyle`(battleRetroMotion.ts)은 역할별.
- **비인간형 파티원** 리소스 id `party-pixel-<칩>` 을 배우 `battleCharacterResourceId` 에 넣는다(스키마 필드 추가 없음, `partyPixelSheets.ts`). 시트 `public/assets/generated/party-pixel/<칩>.png`, 적 도트와 같은 9칸 규격이지만 **왼쪽을 본다**.
  `battleFieldDom` 이 `data-pixel-party` 노드를 만들고 스프라이트 `data-pixel-cell` 로 칸을 바꾼다. 이동은 적 pixel motion 을 가로만 뒤집어 재사용(`battleRetroMotion` partySign),
  직업 스킬 포즈 → 9칸은 `retroPartyPixelCellForPose`(retroSkillTimeline.ts; 몬스터용 `retroMonsterCellForPose` 와 달리 피격은 hit, 기합 skill 은 attack). 묶음이 시트를 등록하기 전에는 배우의 전투 그림이 비어 기존 폴백을 쓴다.
- **편집기 스킬 탭** 직업 칩이 100개를 넘어 2단: 1단 계열(전체 · 기본 12 · Actor · People · 동물 · 탈것 · 몬스터 파티 · 몬스터 스킬, 필터 id `group:<계열>`), 2단 그 계열의 직업(`db-skill-class-second-row`, 최대 116px 스크롤 — People 40칸이 목록을 밀던 것).
  계열이 하나뿐인 옛 프로젝트는 예전처럼 평평한 칩 줄. 무대는 로스터 시전자면 곁에 주인공·수호자를 세우고, 비인간형이면 9칸 시트로 그린다(컷인 초상은 attack 칸). 시작 파티 선택은 `project.database.actors` 전체라 새 배우가 그대로 보인다.
  `?freshProject=1` 세션은 옛 6직업 DB 라 계열 칩이 안 보인다 — 확인하려면 기본 DB(defaultClassRecords 등)를 세션에 넣어 본다.
- **녹화** `node scripts/qa/runtime/retro2003-skills-gif.mjs --set roster [--batch a1]`(묶음 스킬을 그 배우가 세 명씩 조로, 부활 스킬 조엔 쓰러진 주인공) ·
  `--set party-pixel [--batch b1]`(9칸 파티원 통상 공격 → `party-<칩>.gif`, windup·attack 칸 노출 판정). 녹화 배우 레벨 = max(22, 로스터 최고 level). 묶음이 비면 「녹화할 항목이 없다」로 멈춘다.

#### 스킬 기믹 명시화 (2026-09-29)

사용자 신고 「스킬 효과가 다 데미지만 주고 끝」 — a1 56개 중 순수 1타 27개·다단 0개, 보조는 거의 공격↑. 원인은 `deriveRosterSkillSeed` 가
설명 낱말로 추측한 것. 이제 계약 `RetroClassSkill.mechanic`(선택, 어휘·**직업 설계 규칙**은 `src/assets/retroSkillMechanics.ts` 머리 주석)이 있으면
`applyRetroSkillMechanic`(retroRosterRecords.ts)이 유도 레코드 위에 덮는다 — 적힌 필드가 우선, 나머지(위력·MP·연출)는 유도 그대로. 없으면 예전 유도.

- 엔진 확장: `SkillRecord.hpCostPercent`(시전 시 최대 HP N% 대가, 1 밑으로 안 깎음, 시전자 자신 대상 damage 엔트리) ·
  `drainPercent`(준 피해 N% 회복, affects mp 면 MP, 자신 대상 healing 엔트리, 메시지 「○○이(가) N 회복했다!」). runtime.ts `paySkillHpCost`/`applySkillDrain`(gen1 경로 제외).
  편집기 전투 규칙 카드에 숫자 칸 둘(`feature16-hp-cost`·`feature16-drain`).
- 기본 DB 상태 8종 추가: state_blind(accuracyModifier 50 — **통상 공격만** 본다) · state_stop(freezesGauge+restrictsAction, 2턴부터 50%) ·
  state_protect/shell(물리/마법 방어 1.5배) · state_berserk(attackRandom, 공 1.5배) · state_petrify(incapacitates) · state_wet(번개 A·불 D) · state_oiled(불 A).
  배지 토큰 STP·PRT·SHL·BSK·STN·WET·OIL(battleFieldDom `stateIconToken` + 03-vxace-status-nodes.css). 자동 부활은 엔진에 없어 뺐다.
  새 프로젝트는 처음부터, 기존 프로젝트는 로드 때 `ensureRetroRosterRecords` 가 빠진 id 만 심는다(2026-09-30).
- 함정: 다단(`hitSequence`)은 회마다 상태 판정 — 첫 타의 기름이 둘째 타 불을 약점으로 만든다(듀얼 카타스트로프). `formula` 는 방어 경감을 건너뛴다.
  `priority` 는 strict 턴제에서만 순서를 바꾼다(ATB 에선 무효). 자기 버서크는 녹화 큐를 멈춘다(배우가 명령을 안 받는다) — 쓰지 않았다.
- a1.ts 의 mechanic 은 손으로 채웠다. 생성기(`lib_r2w1.py --emit a1`)로 다시 뽑으면 사라진다.
- 녹화는 스킬마다 숫자 팝업·메시지 창 문장·상태 배지를 report.json evidence(`popups`·`lines`·`statuses`)에 남긴다. 전후 표 `.omo/r2check/a1-v2/MECHANICS.md`.

#### 15칸 파티원 시트 · 크기 규칙 · 3차 몬스터 (2026-09-29)

- **15칸 시트**: `RetroPartyPixelSheet.rows`(retroRoster.ts) 3 = 옛 9칸, 5 = 3×5 — 행 3 `cast_charge·cast_raise·cast_release`, 행 4 `leap·buff·finisher`
  (`PartyPixelExtraCell`, pixelEnemySheets.ts). 칸 자리는 `partyPixelFrame`/`partyPixelBackgroundPosition`(partyPixelSheets.ts)만 쓴다 — 9칸 시트는 확장 칸을
  windup·move·attack 으로 물린다. `retroPartyPixelCellForPose` 가 사람 포즈(시전 3단·evade·skill·defend)를 확장 칸으로 보낸다. `background-size` 는 `300% × rows·100%`.
- **크기 규칙** `art`: 1(기본) = 칩 × 1 로 그린 시트, 화면 상자 = 셀 × 2 · 2 = 칩 × 2 로 그린 시트(b1·b3·b4 재작업), 상자 = 셀 × 1(`PartyPixelSheet.box`).
  어느 쪽이든 칩 한 픽셀이 화면 2px 라 사람 파티원(전투 도트 = 칩 × 1)과 키가 같다. 사용자 「몬스터가 너무 크다」 실측: art 없이 칩 × 2 면 사람의 두 배였다.
  편집기 무대(databaseSkillRetroStage)는 art 2 노드를 발 줄 기준 `scale: 0.5`. 상자가 96px 를 넘는 파티원은 반폭만큼 왼쪽으로 당긴다(무대 오른쪽 잘림 — 범선·비공정).
- **People 준비 목록** `charsetBattlerReady.ts` 는 생성 파일이다. People 시트 PNG 가 늘면 `node scripts/content/sync-charset-battler-ready.mjs` 를 돌려야 배우가 그 시트로 선다
  (빠졌을 때 증상: 공주 등 People 배우 40명이 전부 공용 폴백 도트로 섰다).
- **필살기 컷인**: 시전자 스프라이트를 그 순간 칸 그대로 2배로 떠 오던 것 → 전투 시트 맨 왼쪽 위(전신 대기) 칸, 잘라내지 않고 1배, 띠에 「이름 · 스킬 이름」.
- **3차 로스터 m4~m6**: OPRN 자체 몬스터 걷기 칩 `public/assets/generated/charsets/Monster4~6.png`(RM2K3 288×256, 생성기 `scripts/asset-gen/oprn-charset/monster<N>.py`),
  카탈로그 `oprnMonsterCharsets.ts`(id `easyrpg-charset-monster<N>` — rosterChip 규칙과 맞추려고 RTP 접두를 쓴다, charsetCatalog·리졸버·참조 검증에 배선).
  24직업 × 8 스킬, 전투 15칸(칩 × 1). 전체: 직업 124 · 스킬 992 · 파티원 9/15칸 시트 64.
- 녹화 `--set party-pixel` 64/64, 묶음 m4·m5·m6·b1·b3·b4 각 64/64 통과(2026-09-29 20:56).
  a1 녹화 56/56 통과: 대가·흡수·MP 전환·다단 타수·기름→불 약점(둘째 타 1.7~2.2배)·스톱·암흑이 기록에 남았다.
  흡수 회복 문장은 `enemyActionDirectorState` 가 HP 회복을 피해로 쓰던 것을 고쳤다.
- **상태 표시 (2026-09-29 2차, 녹화 `.omo/r2check/a1-v3/DISPLAY.md`)** — 사용자 「여전히 데미지만 주고 끝」. 원인 셋:
  ① 적 배지는 retro2003 이 대상 선택 때만 펼치는 `.battle-enemy-chrome` 안에 있어 늘 숨었다(아군은 필드 머리 위, 이웃 사이라 누구 것인지 모름).
  ② 상태 엔트리(stateAdded/Removed)가 userRecordId·targetId 를 들고 있어 시퀀서가 `enemyActionDirectorState` 로 보내 「발키리의 공격!」으로 읽혔다.
  ③ retro2003 메시지 창은 **첫 줄만** 보인다(`.battle-message-line ~ .battle-message-line { display:none }`) — 둘째 줄 결과문은 원래 안 보인다.
  고친 것: retro2003 적 배지는 노드 직계(`enemyIconsOutsideChrome`) + 시트 첫 칸 위 빈 줄 비율 `--battle-sprite-top-pad` 로 그림 머리 위,
  아군 배지는 파티 창 state 칸(`partyStatusRowsCarryIcons` 에 retro2003, 필드 배지는 CSS 로 숨김, 두 개까지). 상태 엔트리는 `STATE_ENTRY_KINDS` 로
  `timelineDirectorState` → 「슬라임 1은 스톱에 걸렸다!」「…의 공격이 올랐다!」(「○○ 상승/하락」 이름) 「…의 암흑이 풀렸다.」 한 줄씩 800ms(`BATTLE_STATE_LINE_MS`).
  피해 0 보조 기술은 둘째 줄(효과가 충분하지 않았다)을 떼고, 뒤따르는 상태 변화가 없는데 기술에 상태 부여가 있으면 recover 뒤 「…에게는 효과가 없었다.」 한 비트(`supportOutcome`, 기술은 이름으로 찾는다).
  stateAdded 는 `DamageFeedback.label` 팝업(숫자 경로 재사용, `battle-damage-popup-status`, battleDom 이 원장·타격·효과음을 건너뜀)으로 상태 이름이 떠오른다.
  이미 걸린 상태라 새로 안 붙었으면 「…은 이미 프로텍트 상태다.」(실패 아님). gen1 주요 상태가 서로 달라 안 붙었으면(화상 중에 마비 등) 「…은 이미 화상 상태다.」— 「효과가 없었다」로 읽히면 기술이 빗나간 것처럼 보인다. 피해 기술의 부가 실패는 이 문장을 쓰지 않는다. 훔치기처럼 action 없이 special 한 줄만 남기는 명령은
  명령 대사가 그 엔트리를 차지해 결과가 사라졌다 → 명령 줄 뒤에 special 줄을 따로 읽힌다(`specialAfterCommand`).
  **막힌 기술의 한 줄 도움말 (2026-10-30):** 질문 줄 자리의 한 줄 도움말(`syncBattleSkillHintLine`)은 막힌 기술이면 사유를 **앞에** 둔다 — 「이미 공격 상승 · MP4 · 아군 전체 · 공격 상승」. 사유를 뒤에 붙이면 창을 넘쳐 말줄임으로 「왜 못 쓰나」가 잘렸다.
  **헛차례 막기 (2026-10-30, 이세계 고딩 첫인상 리뷰):** 상태 부여는 이미 걸린 상태의 지속 차례를 늘리지 않으므로(`applyStateEffects`) 위 문장이 나오는 차례는 그냥 사라진다. 순수 보조 기술(효과 support·상태 add 만·능력치 단계/날씨/기믹 없음)이 고를 수 있는 모든 대상에게 이미 다 걸려 있으면 기술 메뉴가 회색(inert)+사유 「이미 공격 상승」으로 막고, 아군 대상 행에도 같은 메모가 붙으며, 자동 전투의 남는 기술 고르기(`fallbackLearnedSkill`)도 건너뛴다 — 판정 `src/battle/battleSkillRedundancy.ts`.
  **결과 상자·적 이름표 자리 (같은 날):** 결과 상자는 가운데에 뜨되 아군 몸통을 덮으면 적 쪽으로 `translate` 만큼 비킨다(`battleResultPlacement.ts`, 측면 대각선의 뒷줄 주인공이 사라져 보였다). 저작 승리 ME 가 없을 때 합성 팡파레는 약 2.4초. 적 이름표(`.battle-enemy-chrome`)는 도트 측면 진형 벌리기 상자에 함께 들어가고(겹침 허용 0), 이름표 아래끝이 전장 보이는 아래끝 4px 위에 오도록 적을 올린다(`enemyPlateFloors`, 노드마다 한 번 재서 `data-plate-drop-px` 에 적는다).
  배지는 스냅샷이 아니라 **재생된 타임라인** 기준 — `stateView` 가 아직 재생 안 한 stateAdded/Removed 를 되감아 「걸렸다!」 비트에 붙는다.

## 타격감 층 (2026-09-25)

**2026-10-02 측면 전투 수정:** 도트 계약의 타이머와 WAAPI까지 멈추는 표시 시계, 실제 검 포즈/착탄음 정렬,
픽셀 접촉 섬광/반동/숫자, 도트 CSS의 정지 우선순위는 [battle-impact-contact.md](battle-impact-contact.md)가 정본이다.
아래의 "CSS만으로 진짜 정지" 및 recover에서 110ms를 빼는 옛 계약은 도트 재생기에는 적용되지 않는다.

사용자 신고 「게임적인 느낌이 거의 안 든다, 타격감이 없다」. 출하 player 녹화로 원인을 쟀다:
히트스톱은 무대 1.2% 맥동뿐 아무것도 멈추지 않았고, 30% 미만 피해는 흔들림 0px, 필드 플래시는
34% 흰 막 320ms ease-out(안개), 피해 숫자는 크기 고정 0.9초 부유, 아군 전진은 130ms 에 도착해
340ms 서 있다가 맞혔다. 부품은 있었고 **수치와 시간 구조**가 문제였다.

- CSS 소유: `src/styles/runtime/battle/22-hit-feel.css`. `runtime/index.css` 에서 **스킨 시트 뒤**(`_windowskin.css` 다음)
  에 로드된다 — 같은 특정도의 스킨 규칙을 이긴다. 순서는 `test/playerRuntimeCss.test.ts` 가 고정한다.
- **2026-09-27 보정 (프레임 실측, `~/claude-viz/combat-hit-feel.html`):** 팝업이 히트스톱에 멈춰 opacity 0 인 채로 있어 숫자가
  착탄 234~333ms 뒤에야 떴다 → 팝업은 정지 대상에서 빼고 0% 프레임부터 불투명(1~9ms). 점멸은 visibility → opacity 0.38
  (적이 두 프레임 사라졌다). 필드 흰 막 34/50% → 16/30%. 플래시·흔들림·펀치는 다음 rAF 가 아니라 착탄 프레임에
  동기로 붙는다(리플로우로 재시작). 세기표 2/5/8/12px, 통상 리듬 50ms×3. `BATTLE_ACTING_MS` 470→400,
  `BATTLE_IMPACT_MS` 430→400. 아래 항목의 옛 수치는 이 줄이 이긴다.
- **진짜 히트스톱:** `.battle-hit-stop` 동안 배틀러·파티 행 애니메이션을 `animation-play-state: paused` 로 멈춘다.
  흔들림(`.battle-field` 애니메이션)과 필드 플래시는 계속 돈다. 맞은 쪽 이미지는 흰 실루엣(`!important` —
  분해·기절 키프레임과 스킨 filter transition 을 이겨야 한다). 파일 **맨 끝**에 둔다: 이 파일의 다른 `animation` 단축
  속성이 play-state 를 running 으로 되돌린다. 정지 길이는 기존 시퀀서 비트(110ms × weight) 그대로다.
- **점멸:** 정지가 풀리는 순간(`battleDom.onHitFeel(false)`) `blinkBattlerNode` 가 `battle-hit-blink-off` 를 55ms 간격 3회 토글.
  visibility 라 idle·숨쉬기 애니메이션 슬롯을 건드리지 않는다. 격파 대상·reduced-motion 은 건너뛴다.
- **흔들림은 자기 클래스:** `battleJuice.flashBattleField` 는 `battle-hit-shake` + `--battle-hit-shake-*` 를 쓴다.
  스킬 애니메이션 층(`battleAnimationDom.applyTimingEffects`)이 `battle-screen-shake`·`--battle-shake-*` 를 프레임마다
  다시 쓰고 지워서, 같은 이름이면 타격 흔들림이 착탄 직후 사라졌다(실측). 세기표 `HIT_INTENSITY_STYLE.shakePx` 는
  2/3/7/11(graze→crushing), 리듬 `SHAKE_RHYTHM` 은 60ms×2 … 80ms×4. 포켓몬은 흔들지 않는다.
- **하드 플래시:** `battle-flash-snap`(45% 유지 후 끊김, 130/190ms). 아군 피격은 `flashBattleField(..., { hurt: true })` →
  `battle-flash-hurt` 붉은 비네트. 포켓몬은 필드 플래시를 끈다(적 공격 때 회색 막의 원인).
- **숫자:** `battle-damage-bounce`(튀어 올라 떨어져 한 번 튕김). 크기는 `--pop-scale` = 노드의 `data-hit-intensity`
  (0.85/1/1.3/1.6, `showDamageFeedback`), 급소 ×1.2. 파티 카드 팝업·빗나감·회복·방어는 옛 연출.
- **명중 파편:** `spawnHitSparks(node, intensity)` 5~12개, 막타는 격파 조각이 대신한다. 포켓몬·reduced-motion 숨김.
- **예비동작:** `applyActionMotion` 이 사용자 노드에 `data-motion-phase`(= 비트 kind)와 `--motion-beat-ms` 를 심고,
  approach 의 lunge 는 `delay = 비트 − 240ms`, back-in 곡선으로 비트 끝에 도착한다. impact 의 lunge(적 내리찍기)는 60ms.
- **공격자 표시(정면):** 아군을 그리지 않는 스킨은 행동 아군의 파티 행에 `is-acting`(앞으로 나옴·강조).
- **HP 잔상(유리 창):** `.battle-stat-bar-hp::after` 가 같은 `--battle-stat` 폭으로 360ms 뒤 440ms 따라 빠진다. 채움은 90ms.
  포켓몬 HP 바는 `::after` 가 「체력」 라벨이라 잔상 대신 620ms 로 눈에 보이게 줄어든다.
- **포켓몬 기절:** 흐려지는 대신 `pkmn-battler-sink`(translate 100% + 아래쪽 clip)로 발판 아래로 꺼진다.
- **포켓몬 타격 (2026-10-02):** ① 돌진·넉백 방향은 상대 쪽 대각선(내 몬스터 +x·−y, 상대 −x·+y, `05-poses-motion.css`) — 옆 구도 부호를
  쓰던 때는 돌진이 상대에게서 멀어졌다. ② 파티 몬스터 배틀러는 런타임 id `mon:<instanceId>` 로 맞는데 노드 testid 는 recordId 라
  `findBattlerNode` 가 못 찾아 **적이 내 몬스터를 때려도 넉백·흰 실루엣·점멸·이펙트 위치가 하나도 안 붙었다** → 노드에
  `data-battler-id`(= 런타임 id)를 찍고 마지막 폴백으로 찾는다. ③ 화면은 여전히 흔들지 않고, 맞은 몬스터 **그림만** `pkmn-hit-shake`
  (300ms, 6→2px 좌우)로 떤다 — 히트스톱 동안은 ① 정지 규칙에 붙들려 흰 실루엣, 풀리면서 떤다.
  QA 함정: 연출 중 Z 는 5배속 넘기기(`beginSkip`)라, 메시지를 Z 로 넘기는 녹화는 적 턴이 0.2초로 지나간다 — `data-battle-sequence-busy` 동안은 누르지 말 것.
- **포켓몬 동작 템포 1.5배 (2026-10-02):** `battleDom` 의 `POKEMON_MOTION_TEMPO` → 시퀀서 훅 `motionTempo` 가 행동 비트(예고·돌진·회복)만
  줄인다(`tempoActionBeats`). 히트스톱(110ms)과 대사 읽기 시간은 그대로 — 히트스톱까지 줄이면 타격이 가벼워진다. 이펙트 프레임은
  `data-battle-motion-tempo` 를 `battleAnimationFrameMs` 가 배속과 곱하고, 착탄 오프셋도 같은 배율로 줄인다. CSS 전환 길이는 손으로 맞췄다:
  돌진 `--motion-lunge-ms` 160ms(22-hit-feel ⑦, 기본 240), 포켓몬 lunge/return/knockback 95/120/80ms, `pkmn-hit-shake` 200ms.
  실측(3대진 평균): 돌진→착탄 471→318ms, 적 공격 866→611ms, 한 차례 1.89→1.39초. 효과음은 원래 울리고 있었다(착탄 10ms 안에 타격 샘플 +
  `thud`) — GIF 녹화에 소리가 없었을 뿐이다. 소리 포함 녹화는 실시간 MediaRecorder 가 headless 에서 ±0.15초 흔들리므로, 소리를 「악보」로
  적어 OfflineAudioContext 로 다시 렌더한다(QA 스크래치 `qa-runs/battle-sfx/audio-score.js`).
- **포켓몬 타격 안무 (2026-10-02, `battlePokemonMotion.ts`):** 「공격하는 느낌·맞는 느낌이 없다」 진단(25fps 칸 단위): 돌진 72px 로 상대(약 300px)에
  닿지 않았고, 맞은 쪽은 노드 filter(밝기 1.5)·`battle-juice-hit`(밝기 1.9, 0.3초)·기술 대상 섬광이 겹쳐 **발판째** 0.36초 바랬으며, 내 몬스터는
  반투명 점멸로 「사라지는」 것처럼 보였고, 적 돌진은 정지 비트 60ms 안에 끝났다. 지금은 그림(battlerSpriteNode) 단위 WAAPI 가
  `translate`·`scale` 개별 속성으로: 예비(뒤로 14px 웅크림) → 상대 몸 앞끝까지 대각선 돌진(늘어남, 비트 끝 `--motion-lunge-ms` 동안) →
  정지 비트 동안 접촉 자세(찌그러짐) → 살짝 지나쳤다 제자리. 맞은 쪽은 정지 동안 16px 밀린 흰 실루엣 → 풀리며 48px 날아갔다 떨며 복귀(380ms)
  → 두 번 꺼졌다 켜짐. 적의 돌진도 예고 비트 끝에 같은 모양으로 온다. 함정: ① 발판이 노드 `::before` 라 노드를 옮기면 발판도 움직인다 —
  노드 모션 클래스의 transform·filter 는 포켓몬 CSS 가 끈다. ② CSS 히트스톱(`animation-play-state: paused`)은 WAAPI 를 멈추지 않는다 — 정지는
  키프레임으로 붙든다. ③ 넉백 방향을 착탄 순간의 공격자 그림 위치로 재면 공격자가 상대 몸 안에 있어 **뒤집힌다** — 돌진 시작 때 제자리에서 잰
  단위 벡터를 쓴다. ④ 기술 애니메이션 화면 섬광(저작 0.85×2)은 포켓몬에서 0.32 한 번(140ms), 대상 섬광 tint 는 끈다. 강타·급소·막타만
  필드를 3px 흔든다(`pokemonHeavyShake`). jsdom 에는 `animate` 가 없어 단위 테스트 대신 녹화로 검증했다.
- **포켓몬 기술 움직임 종류 (2026-10-02, `battle/pokemonMoveMotion.ts` → `battlePokemonMotion.ts`):** 기술 수백 개를 따로 연출하지 않고
  「움직임 종류 하나 + 저작 이펙트 하나」로 조합한다. 종류 7개: 접촉 · 발사체 · 현장 발생 · 범위 · 능력 올리기 · 상태 걸기 · 회복.
  판정 순서(`pokemonMoveMotion`): 저자 `SkillRecord.moveMotion` > 효과 healing → 회복 > 피해 없음 → 상대 대상이면 상태 걸기, 아니면 능력 올리기
  > `allEnemies` → 범위 > 이펙트 id 가 번개·빛기둥·바위 솟음(`STRIKE_ANIMATION`) → 현장 발생 > 물리(attack) → 던지는 이펙트(`THROWN_ANIMATION`)면
  발사체, 아니면 접촉 > 나머지 특수 → 발사체. 기술이 없으면(일반 공격·적 기본 공격) 접촉. 물대포(`water_column`)는 물줄기라 발사체다.
  색은 속성 → 이펙트 낱말 → 흰색(`pokemonMoveColor`). 자료집 스킬 → 1세대 카드의 「움직임」(`db-field-skill-move-motion`, 「자동 (판정)」 + 7개)이
  덮어쓴다 — 생략하면 저장하지 않는다. 모든 종류가 같은 박자다: 쓰는 쪽 준비·발동은 approach 비트 안, 비트 끝에 맞는 쪽에 닿는다.
  **접촉이 아닌 종류는 저작 기술 이펙트를 착탄 순간에 붙인다**(`animationImpactMs` 가 1 을 돌려준다) — 그대로 두면 불꽃 폭발이 빛 덩이가
  닿기 전에 상대 자리에서 먼저 터졌다. 보조 기술은 approach 가 가벼운 무게라 190ms 남짓이어서 그 안에 뛰면 안 읽힌다 — 부르는 동작은
  `CALL_MS` 620ms 로 비트보다 길게 두고 제자리 복귀를 그 뒤로 미룬다(`holdUntil`). 범위기 충격파는 쓰는 쪽 발밑에서 퍼지는데 큰 뒷모습 그림이면
  화면 아래로 잘리므로 맞는 쪽 발밑에도 고리를 하나 더 둔다. 필드 흔들림은 행동 하나(`actionId`)에 한 번.
  능력 오름·상태 화살표는 기술 색이 아니라 관례 색(빨강 ▲·파랑 ▼)이고 흰 외곽선을 두른다 — 속성 없는 보조기는 흰색이라 밝아진 그림 위에서 사라졌고,
  파랑 ▼는 파란 몬스터 위에서 사라졌다. `clip-path` 는 `filter` 뒤에 적용돼 외곽선까지 잘라 내므로 바깥 조각(외곽선)과 안 조각(삼각형)을 나눈다.
  적 행동 비트(`planEnemyActionBeats`)는 2026-10-02 전에는 `targetId` 를 feedback 에서만 얻어 **피해 없는 적 기술(약화·수면)은 대상이 비었다** —
  시퀀서가 내 쪽처럼 `entry.targetId` 를 넘긴다(단위 테스트 없음, 녹화로 확인).
- **포켓몬 타격감 2차 (2026-10-02):** 40ms 단위 녹화 진단에서 착탄 프레임이 가장 흐렸다 — 화면 섬광·정지 중 필드 밝기 올림
  (05-poses `contrast 1.08 brightness 1.05`)·정지 내내 흰 실루엣이 겹쳐 하늘이 217→234 로 옅어졌다. 지금: ① 흰 실루엣은 한 프레임(≈45ms, 급소 70ms)만 —
  22-hit-feel ① 의 `!important` filter 를 포켓몬 CSS 가 `var(--pkmn-hit-flash)` 로 바꾸고 안무가 그 변수를 WAAPI 로 넘긴다(`@property` 등록).
  정지 중 필드 filter 끔, 몸으로 치는 기술의 화면 섬광 끔(나머지 0.18·100ms). ② 정지 동안 맞은 쪽 ±4~8px 진동, 때린 쪽 ±2px.
  ③ 착탄 「팍」(`impactBurst`: 16각 별 + 맞은 방향 파편)과 카메라 킥(`cameraKick`, 2~6px + 1.2~3% 확대)이 **모든** 타격에 온다 —
  「강타만 흔든다」 포켓몬 문법에서 벗어난 사용자 결정이다. 넉백 거리·기울기는 세기(`PokemonHit.power` = 최대 HP 대비 피해 × 2.5, 급소 ≥0.8)에 비례.
  급소·막타·강타는 필드 한 프레임 번쩍임 + 6px 흔들림. ④ HP 잔상: 채움 260ms, 깎인 몫은 흰 잔상(`--pkmn-hp-ghost`, 트랙 배경 그라디언트 —
  바의 `::after` 는 「체력」 글자라 못 쓴다)이 420ms 머물렀다 560ms 에 따라 빠진다. 저작 타격 이펙트는 접촉도 착탄 순간에 붙이고(별이 85ms 먼저 떴다),
  베기 궤적은 포켓몬에서 그리지 않는다.
  3차(같은 날 평가 후): 타격음 아래층이 세기를 따른다(`battleSfx.playBattleImpactLayer` — 저음 135→80Hz·길이 0.13→0.33초, 0.3 부터 「퍽」 잡음,
  0.7·급소부터 62Hz 울림 + 높은 「딱」). 세기는 안무와 같은 `pokemonHitPower`. 이 층은 UI 합성음 master(0.14)가 아니라 착탄 버스(0.42)로 나간다 —
  master 를 거치면 녹화 저음 대역 에너지가 층을 넣기 전과 같았다(샘플은 0.4 로 곧장 출력). 타격 샘플 자체도 세기에 따라 크기 0.75→1.3배·
  높이 1.12→0.82배(`emitBattleJuice(..., shape)` → `playBattleSample(id, volume, rate)`). 사건 1개 = 소리 1개 원칙은 그대로다. 착탄 별은 번짐 없는 4겹 별
  (어두운 테 · 기술 색 · 노랑 · 흰색)을 `steps(1, end)` 로 바꾼다 — 그라데이션 + drop-shadow 는 도트 몬스터 옆에서 혼자 매끈했다.
  카메라 킥 하한 4px, 넉백 배율 발사체·범위 0.95 · 현장 발생 0.8.
- **포켓몬 효과음 타이밍 (2026-10-02):** 신고 「소리 나오는 타이밍이 매우 이상하다」. 녹화 소리 악보에 호출 스택을 남겨(`audio-score.js` 의 `who`) 쟀다.
  타격 샘플·아래층은 착탄 ±10ms 로 맞았는데 **저작 이펙트의 타이밍 효과음이 착탄 뒤 160~420ms 에 한 번 더** 났다 —
  안무가 이펙트를 착탄 순간에 마운트하는데(`animationImpactMs` = 1) 재생은 프레임 0부터라, 효과음이 걸린 프레임까지 그만큼 늦었다
  (몸통박치기 +174 · 물대포 +272 · 불꽃 +220 · 번개 +159ms). 첫 재생 소리가 디코드 캐시에 없으면 `new Audio` 로 물러나 더 늦었다(Fog1 +421ms).
  또 확정 순간 휘두름(attack1)이 착탄 280ms 전에 불꽃·번개에도 울렸다. 지금:
  ① **이펙트 재생 계획** `battleAnimationLeadPlan(animationId, availableMs)` — 착탄 프레임(효과음·섬광·흔들림이 걸린 첫 프레임) 앞 프레임 중
  approach 안에 들어가는 만큼은 **앞당겨 틀고**(`leadMs`), 안 들어가는 맨 앞만 **건너뛴다**(`skipFrames`). 접촉·발사체는 몸·빛 덩이가 다가감을 그리므로
  0을 넘겨 착탄 프레임부터, 현장 발생·범위·보조는 이펙트 자체가 다가감(내리꽂는 번개·솟는 가시·떨어지는 운석)이라 approach 길이를 넘긴다 —
  처음엔 전부 건너뛰어 번개·운석의 내려오는 칸이 사라졌다(적대적 QA). battleDom 의 `animationImpactMs(animation, approachMs)` 가 계획을 세우고
  `onEntryAnimation` 이 씬 루트 `data-battle-animation-skip-frames` 로 넘기면 `mountBattleAnimationPlayback` 이 거기서 시작한다(본체 `data-playback-start-frame`).
  그보다 먼저 시작했어야 할 후속은 그만큼 진행된 칸부터, 이미 끝났어야 할 후속은 틀지 않는다. 시퀀서는 `animationRemainingMs` 로 recover 를 실제 끝에 맞춘다.
  ② 전투 시작 때 `preloadAllBattleAnimationSounds()`(+ 행동 시작 때 `preloadBattleAnimationSounds`) — 3배속이면 approach 가 60~110ms 라 행동 때 받으면 늦었다.
  ③ 휘두름은 포켓몬 스킨에서 접촉 기술만, 착탄 160ms 전 — 타격감 프리셋(light 포함)과 무관. 무장은 명령마다 새로 정한다(막힌 행동의 무장이 남아 엉뚱한 휘두름).
  ④ 신호(cue)와 이펙트(animation)가 같은 샘플을 80ms 안에 내면 하나만 — **언제나 신호가 남는다**(이펙트가 먼저면 멈추고 신호로 바꾼다).
  회복은 hit-heal 과 회복 이펙트가 같은 Recovery5 라 겹쳐 울렸고, 물기(damage2)·몸통박치기(blow4) 이펙트는 타격 신호와 같은 샘플이라 먼저 온 쪽을 남기면
  세기 모양(크기·높이)이 사라졌다. 같은 출처끼리·출처 미지정(`other`)은 합치지 않는다(빠른 배속에서 매 프레임 같은 소리를 내는 저작).
  ⑤ 고르기 확인음(Decision1, 크게 들리는 길이 약 0.5초)은 행동 approach 가 시작되면 150ms 동안 거둔다(`fadeBattleCue`) — 꼬리가 착탄과 겹쳤다.
  결과(같은 시드 재녹화): 효과음이 타격음과 −22~−34ms 로 붙는다.
  단위 테스트 `test/battleAnimationFollowUps.test.ts` 「앞 프레임 건너뛰기」, `test/battleSeSamples.test.ts` 병합·출처(작성만, 미실행).
- **피격 반응 리뷰 반영 (2026-10-02, 사용자 전달 리뷰):** 「충격음이 아니라 피 차거나 피한 소리」·「HP 상자 흔들림이 한 박자 늦다」·
  「맞는 게 아니라 피한 모션, 공이 도착 안 했는데 시작」·「2 깎인 작은 공에 크게 밀린다」. 기하 탐침(`qa-runs/battle-moves/anim.js` `__geoLog`)으로 쟀다:
  HP 상자와 방금 맞은 몬스터가 **+414ms 다음 차례 표시(`.battle-acting` 의 oprn-actor-step, margin-left −16px)로 밀렸다 돌아왔다** — 늦은 흔들림의 정체.
  물대포 꼬리 구슬은 28ms 씩 늦게 떠나 착탄 뒤 112ms 까지 날아왔다. 지금: 포켓몬 스킨에서 차례 걸음을 끄고(20-pokemon-skin ⑤), 꼬리 구슬은 늦게 떠나
  더 빨리 날아 모두 착탄에 함께 닿고, 떠나는 순간 「슈웅」(Wind8 0.22·1.25배속). 피격 반응 자체는 아래 3세대 박자로 바꿨다.
- **포켓몬 3세대 타격 박자 (2026-10-02, pokeemerald 디컴파일 조사):** 「아직 부족하다, 포켓몬 타격감을 연구하라」. 출처(pret/pokeemerald):
  `data/battle_scripts_1.s` BattleScript_HitFromAtkAnimation = `attackanimation → waitanimation → effectivenesssound + hitanimation → waitstate →
  healthbarupdate → datahpupdate → critmessage → resultmessage` — **타격은 두 박자**다(기술 연출의 접촉 → 연출이 끝난 뒤 피해).
  접촉: 몸통박치기(`battle_anim_scripts.s` Move_TACKLE) = 공격자 4프레임에 16px 직선 전진·복귀, 6프레임에 타격 스플랫(고정 크기, **8프레임 뒤 사라짐**) +
  `AnimTask_ShakeMon 3,0,6,1`(2프레임마다 0↔+3px, 12프레임) + 기술 효과음. 피해에 비례하는 떨림은 `AnimTask_ShakeTargetBasedOnMovePowerOrDmg`(피해/12, 1~16px,
  +⌈a/2⌉/−⌊a/2⌋). 물대포는 접촉에서 ±1px 16프레임 + 물 튐 효과음 3번(10프레임 간격). **밀림·흰 번쩍임·카메라 흔들림은 없다.**
  피해: `Cmd_effectivenesssound` 가 SE_KOUKA_L/M/H(별로/보통/굉장, 급소와 무관) + `DoHitAnimBlinkSpriteEffect`(4프레임마다 invisible 토글, 32프레임 = 8번 ≈ 0.53초) +
  `SpriteCB_HitAnimHealthoxEffect`(pokeball.c — HP 상자 y 를 매 프레임 ±1px, 21프레임). 그 뒤 `MoveBattleBar` 로 HP 가 일정 속도(최대 HP<48 이면 1px/프레임,
  바 48px). 색 문턱 50%·20%(9px 이하 빨강). 지금 포켓몬 스킨: 접촉 = 제자리 좌우 떨림(진폭 1+7p GBA px × 1.8 로컬, 2프레임 6번) + 고정 착탄 별 8프레임,
  피해 = 13프레임 뒤 상성 타격음(같은 타격 샘플을 별로 0.6배·높게 / 보통 / 굉장 1.3배·낮게 + 55ms 뒤 한 번 더) + `pokemonDamageBlink`(8번) + `pokemonHudBuzz`,
  HP 는 깜빡임 뒤 일정 속도로(`--pkmn-hp-drain-delay/-ms`, 잔상 없음), 기절음은 HP 가 다 준 뒤. 모든 프레임 수는 동작 템포(1.5)로 나눈다.
  시퀀서 `impactPresentationMs` 훅이 recover 를 피해 박자 + 결과 문장 읽는 박자(40프레임)까지 늘린다.
  **결과 문장은 HP 가 다 준 뒤에**(3세대 resultmessage 자리): 피해 박자가 루트에 `data-pkmn-result-hold` 를 걸면 20-pokemon-skin.css ⑦ 이
  메시지 둘째 줄을 숨긴다 — 예전엔 착탄 순간 피해 숫자가 먼저 나와 바가 줄기 전에 결과를 읽었다. 상성 문장이 있으면 둘째 줄은
  **그 문장만**(「효과가 굉장했다!」, 급소면 「급소에 맞았다! 효과가 굉장했다!」) — 피해 숫자를 붙이면 창 한 줄을 넘어 셋째 줄이 잘렸다(3세대도 숫자는 말하지 않는다).
  **HP 숫자도 바와 같이 센다**(`countPokemonHp`; 세는 동안 `data-hp-countdown` 이 `setVitalNode` 의 덮어쓰기를 막는다).
  상성 배율은 타임라인 `effectiveness`(1 이면 생략)로 싣는다 — 일반 경로는 `battleEffectivenessMultiplier`, **몬스터 전투는 Gen1 경로**
  (`applyGen1Skill` → `applyExactGen1Damage` 가 `typeFactors` 곱을 돌려준다)라 둘 다 배선해야 한다. 문장 배율은 **자속 보정(STAB)을 뺀다** —
  넣으면 물 몬스터의 물 기술이 늘 「굉장」이 된다. `describeEffectiveness` 는 이제 모든 스킨이 켠다(2026-10-24, 폴른 스타 속성 전투) — 포켓몬 스킨은 피해 줄을 문장으로 **대체**하고, 다른 스킨은 피해 줄 뒤에 문장을 **덧붙인다**(`withEffectiveness`, `battleDirectorDom.ts`). 테스트 `test/battleEffectivenessMessage.test.ts`.
  함정(실측): ① 적 HP 상자는 필드의 `.battle-enemy-hud`(포켓몬 스킨에서 숨김)가 아니라 정보 패널 `.battle-enemy-list-row` — 숨은 HUD 를 잡으면 적 HP 가
  착탄 순간 줄고 상자도 안 떤다. ② 아군 몬스터는 런타임 id(`mon:…`)로 맞으므로 대상 노드는 반드시 `findBattlerNode` 로(직접 조회하면 null → 깜빡임 없음).
  ③ 표시 원장 `vitalsFor` 는 `applyFeedback` 이 제자리에서 고치는 객체 — 맞기 전 HP 는 그 전에 떠 둘 것. ④ 바 전환은 타이머보다 한 프레임쯤 늦게 시작한다.
  ⑤ 막타: 원장 `deferDefeat` 로 쓰러짐 표시(.defeated → 쓰러짐 연출·적 HP 행 숨김)를 HP 바가 다 준 뒤(기절음과 같은 순간)로 미룬다 —
  안 미루면 맞는 순간 쓰러지기 시작하고 HP 행이 줄기도 전에 사라졌다. ⑥ 박자 길이는 동작 템포 × **배속**(1.8·3·넘기기 5)으로 줄이고,
  배속이 바뀌거나 같은 대상이 다시 맞으면 `finishPokemonPhase` 가 남은 박자를 즉시 끝낸다(숫자 끝값·CSS 전환 finish·문장·쓰러짐) —
  시퀀서는 남은 지연을 새 배속으로 다시 거는데 이 박자만 옛 배속이라, 넘기기 중 다음 행동이 위로 올라와 결과 문장이 묻혔다.
  ⑦ 박자를 타는 피해 판정은 `usesPokemonDamagePhase` 하나(독 틱 label·MP 피해 제외)를 onDamageFeedback 과 impactPresentationMs 가 같이 쓴다.
  ⑧ 바 길이는 실제로 준 HP(초과 피해 제외)로 잡는다. 감소 모션은 박자 없이 상성 타격음·기절음만. 테스트 `test/battlePresentationDeferDefeat.test.ts`.
  QA: `qa-runs/battle-moves/geoscore.py <run>`(깜빡임·상자 떨림·HP 감소 구간), 탐침에 `eff=`(피해 박자가 본 상성)·`msg=`(메시지 창)가 있다.
  넘기기 녹화는 `SKIP_DURING=1 cap.sh …`(연출 중 Z 연타), 막타는 기술 목록을 화염 4번으로.
  남은 것: 아픈 표정 그림(몬스터 하네스 후보), 타격음 후보 선택(monster-hit-review).
- **발사체는 「입·손」 자리에서 나간다 (`spriteEmitPoint`).** 그림 몸 위쪽 60% 안에서 상대 방향으로 가장 튀어나온 칸(가로 위주, 세로 0.35배).
  런타임은 그림 픽셀을 캔버스로 읽어 캐시한다(가로 스트립은 `data-strip-frames` 첫 칸만). 그림에 `data-emit-x/y`(칸 좌표)가 있으면 그것을 쓴다 —
  몬스터 하네스 `anim.json` 의 `emit` 이 같은 함수로 구한 값이고, 시드 `emit` 으로 손 고칠 수 있다(`openwiki/harnesses/monster-collect-species.md`).
  교차 출처라 못 읽으면 그림 상자 위쪽 앞끝으로 물러난다. 엔진의 `data-emit-*` 배선은 아직 없고 QA 녹화가 주입으로 시연했다(스트립과 같은 처지).
- **몬스터 수집 하네스 그림이 전투에 배선됨 (2026-10-15):** 캠페인 종의 `graphic.monsterResourceId/backResourceId` 가 `harness-monster-<종>-<front|back>`(112×112, `src/assets/harnessMonsterArt.ts`)이면 상대=앞모습·내 몬스터=뒷모습으로 읽고, 대기 스트립(112×N)은 `battlerIdleAnimation()` 이 돌려준다. 적에게도 `applyIdleAnimationToImage` 가 걸리며(`battleFieldDom.ts` enemyButton, 도트 시트 적 제외), 포켓몬 스킨의 `background:none` 이 스트립을 지우던 것을 `_battlers.css` 한 규칙으로 막았다. 번들에 없는 종은 기존 그림. 규칙·대응 표는 `openwiki/harnesses/monster-collect-species.md` 「캠페인·전투 배선」.
- **타격감 프리셋 (2026-09-27):** `system.battleHitFeel` = `impact`(묵직하게, 기본·JSON 생략) | `light`(가볍게 = 이 날 이전 연출) |
  `calm`(차분하게). 정본 `src/project/battleHitFeel.ts`, 자료집 시스템 → 시작 설정 → 전투 설정 `db-field-system-battle-hit-feel`,
  AI `set_project_settings battle.hitFeel`. 루트에 `data-battle-hit-feel-preset` 를 찍는다 — `data-battle-hit-feel` 은 히트스톱 중
  여부(true/false)로 QA 스펙이 이미 읽으므로 이름을 나눴다. impact 의 JS 층은 `battleHitFeelDom.ts`:
  아군 피격 흔들림 바닥 heavy(`hurtShakeIntensity`, 514 HP 중 2 피해도 1.2px → 7px), 히트스톱 중 맞은 스프라이트
  감쇠 진동(`vibrateStruck` — WAAPI 로 **`translate` 속성만**, 정지 CSS 의 paused animation · 넓백 transform 과 안 겹침),
  평타 착탄 `SWING_LEAD_MS`(160) 전 베기 궤적 `.battle-slash-trail` + 휘두름 소리(명령 확정 순간에서 옮김, 스킬은 그대로),
  타격음 아래 합성 저음 `battleSfx("thud")`. CSS(22-hit-feel.css 끝): 파티 행 9px 흔들림·틴트 85%·얼굴 움찔,
  아군 피해 숫자 28px(카드 `overflow` 를 피격 중에만 visible), 방향 있는 카메라 킥(`translate: 0 -9px`, 펀치와 같은 타이머).
  calm 은 무대 흔들림(타격·스킬 모두)·필드 번쩍임·펀치·파편·파티 행 흔들림을 끄고 숫자·HP·점멸은 둔다.
  근거·실측: `~/claude-viz/hit-feel-lab.html`, `output/combat-qa/hitfeel2-{impact,light,calm}/timeline2.json`.
  테스트 `test/battleHitFeelPreset.test.ts`.
- 함정: 헤드리스·고부하에서는 rAF 가 수백 ms 늦어 juice·플래시 클래스가 정지가 끝난 뒤 붙는다(실측 272ms).
  정지 중 상태를 잴 때는 스크린샷이 아니라 동기 `getComputedStyle`·MutationObserver 로 잰다. transition 이 걸린 속성은
  동기 계산값이 **시작값**으로 읽힌다.
- 남은 것: 소리 층(찰칵+쿵 시차·음높이 흔들기), 막타 슬로, 몬스터 대치 초반 피해량(Lv11→Lv3 가 2/25)은 따로 확인.
  회귀: `test/battleHitIntensity.test.ts`.

## 진입 체감 800ms (2026-11-29)

확인 키부터 첫 명령까지가 약 2.0초였다. 커버(플래시 340 + 닫힘 260 + 열림 300) 뒤에 인트로 1200ms가 이어졌고, 무대가 보인 뒤에도 약 800ms를 더 기다렸다. 에디터 테스트 플레이 실측(숲 말벌, SwiftShader): 명령 2052ms → 998ms, 긴 작업 123ms+58ms → 없음, 스크립트 143 → 82ms, 스타일 147 → 120ms, 레이아웃 51 → 25ms. 명령이 뜨는 프레임에 적·파티·창은 제자리에 있다.

- 첫 홀드는 `BATTLE_ENTRY_FEEL_MS`(800). 커버가 이미 쓴 시간(`introElapsedMs`)을 빼서 리빌과 겹친다. 보내기 두 번째 박자·보스 홀드(`BATTLE_INTRO_MS` 1200 · `BATTLE_BOSS_INTRO_MS` 2000)는 그대로다.
- 커버는 플래시 180 + 닫힘 210 + 열림 240. 막대 CSS(160/180ms + 지연 6ms×7)가 국면보다 먼저 끝난다.
- 루트 포커스는 커버가 걷히기 직전(`deferFocus`). 무대 그림 수집은 인라인 URL만 읽고 `getComputedStyle` 을 돌지 않는다.
- 도트 연출 시트·소리 예열은 그 전투 배틀러의 기술만 (`retroBattleFxUrls`). 카탈로그 전체는 받지 않는다.

## 진입 · 결판 · 복귀 연출 (2026-09-25)

출하 플레이어 실시간 녹화(15fps 프레임)로 잰 결함과 고친 자리. CSS 는 `battle/23-entry-exit.css` 한 장이다.

- **진입**
  - 필드 캔버스가 커버 동안 확대·회전하며 빨려 든다. `createBattleTransition(host, schedule, field)` 의 세 번째 인자로
    `playSceneBattle` 이 `scene.game.canvas` 를 넘기고, `setFieldMotion` 이 `battle-encounter-swirl` 을 붙인다.
    키프레임은 **선형 + 앞당김**이다. 처음엔 ease-in 이라 확대 대부분이 닫히는 막대 뒤에서 일어나 보이지 않았다
    (rAF 실측: 400ms 에 scale 1.0, 980ms 에 1.47).
  - 흰 플래시는 두 번 친다. 막대는 가운데서 자라는 V 대신 홀짝이 좌우에서 엇갈려 닫힌다.
    `slide-pokemon`·`curtain-dq` 처럼 막대 방향을 스스로 정하는 스킨은 예외다.
  - 유리 뼈대 인트로는 커버가 걷히는 **동안** 시작한다. 예전엔 걷힌 뒤라 빈 배경만 330ms 보였다.
    적은 검은 실루엣으로 미끄러져 와서 멈출 때 번쩍이며 색을 입는다(120 + index×90ms 지연, 700ms).
- **결판**
  - 시퀀서 훅 `onResultPending(result)` 가 결과 홀드(`BATTLE_RESULT_HOLD_MS` 900) 직전에 한 번 불린다.
  - 결판 막타(뒤에 피해·회복·빗나감 엔트리가 없고 결과가 이미 정해진 격파)는 격파 대사와 **같은 순간**에 이 훅을 부르고,
    대사 체류를 `BATTLE_DECISIVE_KILL_LINE_MS`(240)로 줄인다. 예전엔 대사 660ms + 홀드 900ms 동안 빈 필드였다.
  - `battleDom.showFinaleStamp` 가 필드에 「승리!」/「전멸…」 도장(`.battle-finale-stamp`)을 찍고 루트에
    `data-battle-finale` 을 단다. 승리면 필드가 1.035배 다가오고, 전멸이면 필드가 흑백으로 가라앉는다.
    도주는 도장이 없다. 같은 결과로 두 번 불러도 한 번만 찍는다.
  - 결과 소리(`emitBattleJuice`)와 플래시는 도장과 함께 울린다. 결과 패널은 이미 울렸으면 다시 울리지 않는다.
    도장만 걷고 `data-battle-finale` 은 전투가 닫힐 때까지 둔다. 지우면 패널이 뜨는 순간 줌·흑백이 한 프레임에 튄다.
- **결과 패널**
  - 경험치·골드 수치는 공개될 때 0 에서 최종값까지 520ms 동안 센다(`battleDirectorDom.countUpRewardValue`).
    끝나면 원래 글자로 되돌리므로 최종 `textContent` 는 같다.
  - 확인키 건너뛰기(모두 공개), 감소 모션, rAF 가 없는 환경에서는 세지 않는다. 레벨 업 행은 튀어나오며 테가 퍼진다.
- **복귀**
  - 끝날 때 커버는 스킨 색이 아니라 항상 검정이다. 정면 스킨은 파랑 커버로 페이드해 필드가 파랗게 물든 채 돌아왔다.
  - `BATTLE_TRANSITION_EXIT_MS` 220 → 300. 복귀 열림은 `BATTLE_TRANSITION_RETURN_MS`(460)이고,
    진입 열림(`REVEAL_MS` 300, 인트로 CSS 의 `--battle-reveal-ms`)과 분리했다.
  - 필드 캔버스는 `battle-return-settle` 로 살짝 당겨졌다가 제자리로 내려앉는다.
- **남은 것:** 게이지 흐름에서 인트로 뒤 「행동 게이지가 차는 중」 대기가 약 1.5초다. 초기 ATB 는 규칙 쪽 값이라 이번엔 건드리지 않았다.
- **기본 스킨:** 편집기 기본은 이미 `rm2000`(정면)이다(`DEFAULT_BATTLE_SKIN_ID`, 드롭다운 첫 항목). 라벨에 「(기본)」을 붙였다.

## 전투 리뷰 후속: 상태 안내와 무대 채움 (2026-09-20)

- `battleDom`은 우상단에 `F 자동 꺼짐/켜짐 · Shift 1×/1.8×/3×` 상태를 표시한다.
  연출 빨리감기는 `넘기는 중`으로 구분한다. 버튼 바를 복원하지 않으며, 문구가 바뀔 때만
  `role=status` 내용을 갱신한다. 이벤트 대화/결과 표면에서는 숨긴다.
  스킵 중 Shift로 선택 배속을 바꿔도 효과 data 배속은 5.0을 유지하고 종료 때 선택값으로 복원한다.
- **명령 겹침 막기·배속 이어받기**(2026-10-29 vm3 flash jrpg 「명령마다 4~8초 대기, 지연 중 Enter 누르면 명령이 겹쳐 들어감」): 연출 중 확인키는 쌓지 않고 빨리감기로만 쓴다(예전 그대로). 새로: 연출이 끝나 명령 카드가 뜬 뒤 350ms(`READY_CONFIRM_GUARD_MS`) 안의 확인키는, 카드가 뜨기 전 900ms 안에 연출 중 확인키가 있었으면 버린다 — 넘기려고 누르던 손이 카드가 뜬 순간 공격·대상 고르기로 새지 않는다. 플레이어가 Shift 로 고른 배속(1.8×·3×)은 같은 플레이 동안 다음 전투에 이어진다(`chosenBattleSpeed`, 자동 전투가 올린 배속은 제외). 저작 타이밍 상수는 바꾸지 않았다.
- **연출 빨리감기 3배·히트스톱 유지**(2026-10-29): 연출 중 확인키(첫 번은 흘리던 문장을 끝내고 그다음부터)의 1회성 빨리감기 `SKIP_SPEED` 5 → 3배. 히트스톱 박자(`beat.hitStop`)는 `battleSequencer.playBeats` 가 배속과 무관하게 원래 길이(authored delay)로 기다린다 — 감소 모션일 때만 예전 상한을 탄다. 5배에서는 110~230ms 타격 정지가 41~64ms 로 줄어 손맛이 사라졌다. `pacing-battle` 3-press(연출 시작 250·500ms 에 Enter 두 번): 명령→다음 카드 1.47/0.88s(정지 41~64ms) → 2.29/1.39s(정지 126~229ms, 손 뗀 전투와 같은 길이). 손 뗀 대기 4.6~6.3s 는 그대로.
  측정 `pacing-battle` 시나리오(flash jrpg 해골×2, `QA_MAP·QA_AT·QA_DIR`): 손 안 대면 명령→다음 카드 4.4~6.3초(적 행동 한 번 ≈ 예고 0.8초+결과 0.8초), 연출 중 Enter 연타면 0.7~2.5초. 카드가 뜬 120ms 뒤 Enter — 옛 코드는 명령이 열렸고(겹침) 지금은 버린다.
- 게이지 충전 안내는 `BattleSnapshot.nextReadyBattlerId`를 읽는다. 런타임이 실제 tick과 같은
  `nextReadyBattler`에 양측 생존 배틀러·상태 민첩·스킨 가속을 넣어 계산한다.
  아군 raw gauge 정렬로 다음 차례를 추측하지 않는다. 예측이 없는 구버전 snapshot은 일반 문구를 쓴다.
- 상태 부여/해제/지속 피해/회복/행동 불가 메시지는 `targetId`로 대상 이름을 붙인다.
  동명 적은 기존 `disambiguatedBattlerName` 계약을 따른다.
- `calculateBattleStageScale`은 `min(hostWidth / 640, hostHeight / 480)`의 최대 contain 배율이다.
  0.5 단위 양자화·최소 0.5 제한을 없앴다. host는 조상 transform 이전의 논리 치수로 잰다.
  640×360에서 0.5→0.75(씬 480×360), 426×240에서는 0.5(320×240)다.
  4:3 UI 비율은 유지하며 남는 공간은 host 전체를 덮는 불투명 `.battle-stage`가 가린다.
  mount/destroy는 이 wrapper까지 소유한다. 필드 HUD 숨김 선택자는 `battle-scene`의 직계 여부에 의존하지 않는다.
- 100% 초과 적 이미지 fit은 저작 발 앵커 위/좌우 공간에 맞춰 축소한다. 큰 적 전원을 같은
  하단선으로 밀지 않는다. 경계 밖 앵커만 안전 영역으로 보정하고 실제 y로 depth를 다시 계산한다.
  이웃 이미지 충돌 회피는 별도 과제다. glass 메시지에는 긴 이름이 두 줄로 흘러갈 수 있다.
- `shapeCommandFields`의 중복 `m2Command` case를 제거했다. 공통 shape 경로는 main에 추가된
  카탈로그/필드 타입/선택값 검증을 호출한다. 얕은 객체 검사로 그 검증을 가리면 안 된다.

출하 `player.html`의 세 스킨 브라우저 관측 및 이미지:
`docs/reviews/2026-09-20-battle-review-feedback.md`. 회귀 테스트 코드는 추가/갱신했으나
세션 규칙에 따라 vitest/gates/typecheck는 실행하지 않았다.

## 전투 적대적 리뷰의 무결성 수정 (2026-09-20)

- `resolveOutcome`은 일반/Gen1 승리보다 파티 전멸을 먼저 판정한다. 마지막 적 처치와
  Struggle 반동 전멸이 겹치면 패배이며 보상과 `battleVictory` 자동저장으로 가지 않는다.
- M2 적 HP/MP/상태 변경은 `all`, 실제 배틀러 id, 적 recordId만 해석한다. 빈/삭제된
  대상은 `handled:false`와 기존 unsupported 로그로 남기며 첫 생존 적에게 대체하지 않는다.
  `fields`가 객체가 아닌 명령도 미지원으로 건너뛴다. 저작 도구와 공통 명령 shape 검증은
  `commandId`와 객체 `fields`를 요구한다.
- 전투 admission은 `members` 우선 로스터의 적 존재까지 검사한다. 숨은 적도 포함하며
  누락은 `BATTLE_ENEMY_MISSING`으로 설명한다. raw `Missing enemy` 예외까지 진행하지 않는다.
- 이벤트 `eventLogs`는 진단 자료다. 디렉터 메시지로 투영하지 않는다. 저작 대사는 기존
  `eventPause`/DialogueUI가 표시하고, 대화가 끝나면 현재 명령/행동 안내로 돌아간다.
- F와 Shift 반복 keydown은 토글하지 않는다. Shift 조합 여부는 AUTO/연출 스킵의 조기 반환
  전에 기록한다. AUTO 상태 표시와 화면 배율은 위 후속 계약에서 다룬다.
- 전투 이벤트 타이머는 `timerWrites`와 `timerActivityWrites`에 남은 초와 최종 활성 상태를
  기록한다. 복귀하는 결과의 커밋에서 `applyBattleTimerWrites`가 실제 `runtimeTimers`에
  반영한다. 미수정 타이머의 진행은 보존하고 취소/비복귀 패배에는 적용하지 않는다.
- 액터 레벨업은 HP 최대치를 늘리되 HP 0인 참가자를 소생시키지 않는다.
- M2-092 런타임은 리치 폼의 `{target:"actor",actorId}`와 기존 직접 id/party 형식을
  함께 해석한다. 빈 actorId는 파티 전체 변경으로 확장하지 않는다.

회귀 코드는 `battleReviewIntegrity`, `dbToolsIntegrity`, `battleRewardsToSession`,
`gen1RuntimeExactIntegration`에 추가했다. 이번 세션에서 tests/gates/typecheck는 실행하지 않았다.
출하 `player.html` 브라우저 관측과 범위는 `docs/reviews/2026-09-20-battle-review-fixes.md`.

## 공격 효과음 지연 — 샘플 SE 디코드 캐시 (2026-09-15)

- **증상과 원인.** 전투 타격음(샘플 SE)이 임팩트 비트에 맞춰 발화돼도 소리가 늦게 들렸다는
  사용자 보고. 발화 시점은 정확했다 — 원인은 재생 경로였다. `battleJuice.tryPlay` 와
  `battleAnimationDom.playTimingSound` 는 **소리 한 번마다 `new Audio(url)` + `play()`** 를
  했고, HTMLAudioElement 는 새 요소마다 로드를 기다린 뒤에야 소리가 난다. Chromium 루프백
  실측(Attack1.wav): 첫 재생 74.9ms, 반복 재생 6~52ms 가 출력 레이턴시(~10ms) 위에 누적됐다.
  개발 서버 재검증·콜드 캐시·로드가 높은 박스에서는 이 지연이 수백 ms 로 자란다.
- **계약.** `src/player/battleSeSamples.ts` 가 자원 id 별로 `fetch + decodeAudioData` 버퍼를
  캐시하고 `AudioBufferSourceNode` 로 즉시 재생한다(실측 매 타격 0.0~0.2ms). 실패는 비대칭이다:
  WebAudio 부재와 네트워크 실패는 캐시하지 않고 다음 재생에서 재시도, 디코딩 불가 포맷만 영구
  실패(null)로 기록한다. `playBattleSample` 이 false 를 돌려주면 호출부가 기존 요소 경로로
  폴백해 소리를 내므로 **사건 1개 = 소리 1개** 계약과 샘플 볼륨(0.4)은 그대로다.
- **프리로드 지점은 두 개다.** (1) `mountBattleScene` 진입에서 `preloadBattleJuiceSamples()`
  가 `BATTLE_SFX` + `SFX_FALLBACK` 전부를 디코딩해 둔다 — 블라인드 전환(300ms+) 안에 끝나는
  양이라 첫 타격부터 정시에 소리가 난다. (2) `mountBattleAnimationPlayback` 은 저작 애니메이션의
  `soundResourceIds` 를 마운트 시점에 미리 적재한다 — 프레임이 렌더될 때 정시에 난다.
- **합성 보이스와 컨텍스트를 나누지 않는다.** 샘플 캐시는 `battleSfx.battleAudioContext()` 로
  합성 보이스와 같은 AudioContext 를 쓴다 — 컨텍스트가 둘이면 언락 시점이 갈라져 한쪽만
  무음이 된다. 회귀: `test/battleSeSamples.test.ts`(happy-dom 지시자 필수 — 이 저장소 vitest
  기본 환경은 node 라 `window` 가 없고 battleSfx 가드가 항상 단락된다).

## 전투 UI/UX·모션 적대적 리뷰 5축 후속 (2026-09-14)

읽기 전용 리뷰어 5명(전환·인트로 / 커맨드·대상 / 타격 피드백 / HUD·결과 / 스킨·반응형)이 출하 경로
`player.html` 을 프레임 단위로 재서 낸 71건 중 P0 전부와 P1 대부분을 고쳤다. 아래는 그때 바뀐 **계약**이다 —
이 절과 다른 서술이 충돌하면 이 절이 맞다.

- **전환 커버 색은 막대에만 준다.** `_transitions.css` 의 스킨 색은 `--battle-transition-cover` 변수로
  `.battle-transition-blind-bar` 에 들어간다. 컨테이너(`.battle-transition-blinds`)에 배경을 주면 부착 즉시 화면
  전체가 덮여 플래시·블라인드·인트로 안무가 판 뒤에서 소진된다(실측: rm2000 진입이 "파랑 판 1초 → 하드컷").
  커버 기본색은 `#05070c` 이고 편집기 토큰 `--bg-canvas`(연회색)는 **런타임에서 쓰지 않는다** — 그게 종료가
  "거의 흰 화면 스냅" 이던 원인이다. 열림 막대는 닫힘의 역순 계단(230ms + 최대 70ms = REVEAL 300ms 안).
- **인트로 안무는 커버가 걷힌 뒤 시작한다.** `.battle-scene` 의 `--battle-reveal-ms: 300ms` 를 `02-intro-reveal.css`
  와 `_rm2000.css` 인트로 `animation-delay` 가 더한다. `02` 의 필드 페이드는 삭제(커버가 그 일). 합계는
  `BATTLE_INTRO_MS` 1200 안(300 + 480 + 420). `battleFieldDom` 이 `--enemy-index` / `--actor-index` 를 노드에
  심어 다수 등장 스태거가 실제로 돈다.
- **배속 변경은 걸려 있는 지연도 다시 건다.** `battleSequencer.delay` 는 원장(`pending`)을 갖고 `speedMultiplier`
  setter 가 남은 비율만큼 새 배속으로 재스케줄한다. 인트로 홀드 중 확인키(스킵 5배속)가 실제로 단축된다.
  감소 모션은 `delay` 를 10ms 가 아니라 **`min(ms, 250ms)`** 로 접는다(읽기 시간 보존) 고, 팝업은
  `17-sprint-a-polish.css` 의 1ms 전역 규칙에서 빼 정적으로 띄운다. 전환 오버레이도 같은 미디어쿼리로 1ms.
- **이펙트 착탄 = 임팩트 비트.** `hooks.animationImpactMs(animation)`(battleDom → `battleAnimationImpactMs`:
  효과음·플래시·흔들림이 걸린 첫 프레임 × frameMs)만큼 이펙트 마운트를 approach 끝에서 앞으로 당긴다.
  착탄 정보가 없으면 예전처럼 approach 시작에 뜬다. 막타 확정 시 `confirmTargetSelection` 은 시퀀서 전에
  `syncView` 를 부르지 않는다(busy=false 에서 result 디렉터로 찍혀 필드가 전체화면이 되고 그 프레임에 앵커가
  재어져 이펙트가 138px 아래로 갔다). 대상 노드가 없는 스킨(rm2000 아군)의 이펙트는 파티 카드 행 중심에 놓인다.
- **`findBattlerNode` 는 recordId 조회에서 살아 있는 노드를 먼저 고른다.** 동종 둘 중 1번이 죽은 뒤 2번이 공격하면
  죽은 1번이 예고 모션을 하던 결함. `battle-targeted`(피격 플래시)는 `impact` 단계에만 붙고 다른 단계에서 걷는다.
- **적 대상 국면의 「뒤로」는 순환의 마지막 자리다.** ↓(마지막 적)/↑(첫 적)로 커서가 「뒤로」 행에 가고, 확인키는
  커서가 그 행(또는 포커스)에 있으면 취소를 누른다. 루트는 `data-battle-target-cursor="cancel"` 을 노출하고
  rm2000 은 그때 선택 대상 행의 강조를 낮춘다. **그 국면에서 손·▸ 글리프는 커서 행 하나에만 그린다** —
  스킨의 손 규칙이 `.battle-target-selected`(조준 중인 적)만 보고도 그리면 커서가 둘로 보인다
  (실측 2026-10-23: `rt-scarloxy-double-target-cursor` — 「핀스타 2」 + 「뒤로」). 가드는 세 층에 있다:
  기본 `03-vxace-status-nodes.css` 의 `>` · `_retro2003.css` 의 손 · `20-pokemon-skin.css` 의 ▸,
  그리고 `_rm2000.css` 의 `opacity: 0.5` 는 `content: none` 으로 바뀌었다(반투명 손도 손이다).
  대상 행의 순번은 `.battle-target-ordinal` 별도 노드라 이름이 잘려도 끝에 남는다. 대상 안내 문구는 `disambiguatedBattlerName` 을 쓰고 아군/적 갈래가 같은 어조다.
- **스크롤 큐(▾)는 자기 트랙 높이를 빼고 판정한다** — `contentHeight = scrollHeight − cueHeight`, 끝에 닿으면 끈다.
  포커스: 마운트 직후 씬 루트, 명령 국면 진입 시 커서 버튼, 결과 패널 생성 시 확인 버튼.
- **결과 카드: 첫 확인 = 보상 전부 공개, 둘째 확인 = 닫기.** `revealAllResultRows` 가 `[data-revealed="false"]`
  가 남아 있으면 스테이지를 끝까지 올리고 닫지 않는다. `onResultStage` 는 단조 증가(`Math.max`). 첫 행(경험치)은
  패널과 함께 공개(`stage = min(1, rows)`). rm2000 패널은 `max-height: calc(100% − 32px)`, 키 안내 행이 보인다.
  아이템 드롭은 이름별 한 행에 `×n`. 인트로 배너는 같은 이름을 `이름 ×n` 으로 묶는다.
- **도주음·BGM 정지는 결과가 화면에 도달할 때** — `hooks.onEscapeOutcome(success)` 가 성공이면 `escape` 큐,
  실패면 `hit-miss` 큐. 명령 확정 시점의 `emitSwingJuice` 에 escape 분기는 없다.
- **패배(canLose=false) 종료는 커버를 걷지 않고 넘긴다.** `reveal()` 은 커버를 투명으로 페이드하고
  필드에 `battle-return-settle` 을 붙인다. 게임오버 화면은 z-index 65 로 커버(70) 아래이고
  `terminal-darken` 이 투명에서 시작하므로, 커버를 그 전에 걷으면 살아 있는 필드가 비친다.
  `playSceneBattle` 은 `exitTransition` 소유권만 놓고, 불투명한 exit 커버를 게임오버 암전
  (`fadeOutMs`, 기본 900ms, 감소 모션이면 0)이 끝난 뒤에야 제거한다.
- **rm2000 파티 카드는 스냅하지 않는다.** 명령 카드가 숨는 단계는 `display:none` + `grid-column` 토글 대신 씬
  1열 트랙을 `0px` 로 접고(`transition: grid-template-columns 220ms`) 호스트를 `visibility:hidden` 한다.
  `.battle-flash-hit` 의 고정 4px 흔들림은 `.battle-screen-shake` 가 없을 때만(세기 변수 흔들림이 이긴다).
  gauge 행 열은 `48/80/40/72/48, gap 6` 로 4인·명령 국면 416px 에 든다. 격파 적의 명찰 카드는 620ms 뒤 사라진다.
  메시지 창 점멸 캐럿은 접었다(눌러서 계속 관습이 아니다). 급소 팝업은 `06` 의 `battle-damage-critical-pop`.
- **포켓몬 스킨 파일(`_pokemon.css`)은 팔레트만 갖는다.** `!important` 크림 파티 박스와 씬 배경 `#98d0d8` 을 지웠다
  (4인 파티에서 적을 통째로 가리고 하늘색이 틈으로 샜다). 3인 이상 액터 파티는 `20-…css` 가 행을 한 줄로 접는다.
  `.battle-command` 는 flex(▸ 커서가 같은 줄), 서브메뉴 행 34px, 대상 메뉴 1열, 14층의 `transform: scale(1)`
  삭제(포획 흡수 `scale(0)` 이 살아난다), `.battle-enemy-list-panel width` 는 20층 한 곳만. 교체 후
  `syncActorGroup` 이 필드 스프라이트 집합을 다시 만든다(`battle-actor-switched-in`).
- **rm2003 수동 배치 충돌 회피.** `resolveSkinEnemyPositions` 측면 분기는 앞선 적과 24px 안에 겹치면 자동 진형
  자리 → 오른쪽 48 → 아래 40 순으로 비충돌 후보를 쓴다. 아군은 `x: 196 + i*32`.
- **비활성 행에도 커서가 선다(2026-09-15, 보류 항목 해소).** `disabled` 버튼은 포커스를 못 받고, 커서는 포커스를
  따라가므로 예전엔 화살표가 MP 부족·PP 0 행을 통째로 건너뛰었다 — 감독은 기술이 목록에서 사라진 줄 알았고,
  왜 못 쓰는지는 `aria-label` 에만 있어 눈으로는 읽을 수 없었다. 이제 `commandButton` 은 `disabled` 대신
  `aria-disabled="true"` + `data-battle-command-inert` 를 쓴다. 기존 `:not(:disabled)` 선택자가 그대로 매치하므로
  커서 이동 코드는 **한 줄도 안 고쳤다**. 실행 차단은 클릭 리스너를 안 다는 것으로, 확인키는 `handleConfirm` 에서
  거절음(`command-cancel`)만 울리고 메뉴를 연 채 둔다. 사유는 `.battle-command-reason` 으로 눈에도 보이며
  `detail` 과 같은 말이면 중복 출력하지 않는다. 회색 처리는 `17-sprint-a-polish.css` 와 rm2000·vxace 스킨에
  `[aria-disabled="true"]` 형제 선택자를 더해 유지했다.
  **사유 폭 맞춤(2026-10-31).** 루트 명령의 사유는 버튼 안 한 줄이라 2열 메뉴에서 메뉴 폭을 넘으면 잘렸다(보스전
  「이 싸움에서는 도주할 수 없…」, 960×720). `commandGrid` 가 붙은 뒤 마이크로태스크로 `fitInertReasons(menu)` 를 돌려,
  사유가 메뉴 안쪽 오른쪽 끝을 넘을 때만 실제 남은 폭(BCR ÷ 장면 배율)을 `max-width` 로 주고 두 줄까지 감싼 뒤
  말줄임한다(`data-reason-fit="wrap"`, 인라인 스타일 — 스킨 규칙 특이도가 높다). 넘치지 않으면 손대지 않는다.
  재현: `UIFIT_PROJECT=<player.json> UIFIT_RES=320x240 UIFIT_VIEW=960x720 npm run qa:runtime -- --scenario ui-fit`.
- **결과 문체 통일(2026-09-15, 보류 항목 해소).** `resultLine` 은 `승리`(명사)·`패배했습니다`(합쇼체)·
  `무사히 후퇴했다`(해라체)로 세 갈래였다. 이 슬롯은 디렉터 첫 줄이자 `.battle-result-title` 에 그대로 찍히는
  **제목**이므로(문장은 바로 아래 `rewardsLine` 담당) 셋 다 명사로 맞췄다 — `승리`/`패배`/`후퇴`.
  전투 로그(`battleSequencer`)의 해라체는 의도된 것이라 건드리지 않았다.
- **터치 입력 차단은 이미 걸려 있었다.** `src/player/player.ts:184` 의 `installPlayPointerBlocker(layout)` 가
  플레이 표면 전체(전투 씬 포함)에서 pointer·touch 이벤트를 막는다. 예외는 `touch-controls` 와 `host-fullscreen`
  소유 표면뿐. 별도 작업이 필요 없어 보류 목록에서 뺀다.
- 당시 남겨 둔 전투 배율 정책은 2026-09-20 후속에서 최대 contain으로 변경했다(위 절).
  포켓몬 뒷모습 슬롯은 별도 아트 과제다.
  증거 스크립트는 리뷰 당시 `verify-shots/adv-review-{1..5}/` 와 `verify-shots/after/` 에 남겼다(커밋하지 않음).

## 몬스터 파티의 전투 회복약 자격 (2026-09-24)

`battleItemEligibility.ts`의 `isBattleItemUserEligible`를 가방 목록, 명령 접수,
아이템 효과 실행에서 함께 사용한다. 전투 인스턴스 ID(`mon:monster_2`)는 DB 액터 ID가
아니므로 `isItemActorEligible`에 직접 넘기면 약이 보이지만 선택이 묵살된다.
일반 액터는 recordId와 실제 classId로 기존 자격 검사를 유지한다. 등록된 종족의
몬스터는 액터/직업 제한이 없는 medicine만 허용하며 book/seed의 액터 전용 계약은 유지한다.
사용 제한·대상·HP/MP 회복량·소모 처리는 기존 전투 아이템 계약을 그대로 따른다.
회귀 항목은 `test/battleMonsterMedicine.test.ts`; 세션 규칙상 vitest/gates는 사용자 요청 없이 실행하지 않는다.
실제 플레이 검증은 약 선택 전후 재고·회복 타임라인과 후속 적 반격을 구분해 확인한다.

## 회복 자원·인트로 배너·타이머 write-back 계약 (2026-09-15)

전투 적대적 리뷰 후속으로 고친 세 계약이다. 이 절과 다른 서술이 충돌하면 이 절이 맞다.

- **회복은 자원을 들고 다닌다.** 아이템 회복 결과 `amount` 에 HP 증가와 MP 증가를 합산하지 않는다.
  `BattleTimelineEntrySnapshot.resource` (`"hp" | "mp"`) 가 표시 계층까지 내려가고,
  `battlePresentation.applyFeedback` 은 `resource === "mp"` 인 healing 을 **HP 원장에 적용하지 않는다**
  (MP 표기는 원장이 아니라 최종 스냅샷에서 바로 읽는다). 실측 결함: 마력약(MP+30/HP+0)을 쓰면 파티 카드
  HP 가 250→280 으로 올다가 다음 커맨드 국면에 250 으로 되돌아갔다. 같은 순간 메시지는
  `주인공에게 30 피해!`(팝업은 `+30`) 였다 — `impactLine` 이 `rolled > 0` 을 피해로 먼저 판정했기 때문이다.
  이제 회복 여부는 부호가 아니라 **타임라인 kind** 로 정해지고, 메시지는 `MP를 30 회복했다!` 처럼 자원을 밝힌다.
  팝업도 MP 회복은 `MP +30` 으로 구분한다. 회귀: `test/battleRecoveryResourceDisplay.test.ts`.
  상태만 바꾸는 약(해독초·각성초·맑은 종)은 HP/MP 가 그대로면 healing 엔트리를 남기지 않는다.
  0 회복 줄이 있으면 화면이 「효과가 충분하지 않았다」 또는 파티 약의 「합계 0 회복했다」로 읽고, 다음 줄에서 상태가 풀렸다고 말한다.
  상태가 실제로 바뀌면 사용 선언과 상태 문장만 남긴다. 대상 전원이 HP·MP·상태 모두 그대로일 때만 무효 행동 한 줄을 남겨 효과가 충분하지 않았다고 말한다.
  회귀: `test/battleStatusItemMessage.test.ts`.
- **상태 유지 회복(`stateRecovery`)도 healing 이다.** `feedbackFromTimeline` 이 kind 를 healing 로 분류하지
  않으면 양수 회복량이 피해로 재생되어 팝업 `-8` / HP 50→42 / 메시지 `8 회복했다` 가 한 화면에 겹친다.
- **인트로 배너는 커버가 걷힌 뒤에 뜬다.** `.battle-message-window` 의 `rm2000-banner-in` 지연은
  `[data-battle-director-step="intro"]` 에만 `--battle-reveal-ms`(기본 300ms)를 더한다. 실측 결함:
  씬 마운트 874ms → 커버 960/960px 인 946ms 에 배너 opacity 0.718 — 판이 닫힌 채 페이드인해서 커버가
  배너 글자를 가로질러 잘라먹었다(글래스 스킨). acting/impact/targetSelect 는 지연 0 을 유지한다 —
  전투 중 메시지까지 늦추면 읽는 리듬이 끊긴다. 계측: `scripts/qa/runtime/battle-adversarial-0915.probe.mjs`.
- **전투 종료 write-back 은 전투가 실제로 쓴 타이머만 되돌린다.** `BattleEventStateSnapshot.timers` 는
  timer 조건 평가를 위해 진입 시점 사본 전체를 유지하지만, 세션 반영은 `timerWrites`(전투 이벤트의 `timer`
  커맨드가 기록한 키만)로 한다. 타이머 진행(tick)은 맵 씬(`playSceneTimers`) 소관이라, 사본 전체를 쓰면
  전투 중 만료된 타이머가 진입 값으로 되살아나고 이후 프레임은 만료된 타이머를 건너뛰므로 자동 교정되지
  않는다. `friendshipWrites`/`relationshipWrites` 와 같은 "쓴 키만" 관례다. `timerWrites` 없는 구 스냅샷은
  예전처럼 `timers` 전체를 병합한다. 회귀: `test/battleRewardsToSession.test.ts` 의 `battle timer write-back`.
- **필드 트랙은 전투를 거쳐도 저작 볼륨을 유지한다.** `playSceneBattle` 은 `enterBattleAudio` 가 돌려주는
  **전한** `BattleAudioSession`(resourceId + volume + loop)을 다. resourceId 만 들고 있으면 복귀 시
  `exitBattleAudio` 의 폴백(`{resourceId, loop:true}`)이 gain 을 안 실어, 저작 `volume: 0`(음소거)·저음량이
  기본 믹서 볼륨(0.7)으로 되돌아온다 — 그리고 그 잘못된 값이 `session.audio.bgm` 에 기록되어 이후
  저장·전투로 전파된다. 회귀: `test/battleResultTransitionFailure.test.ts` 의
  `keeps the authored field volume through the battle round trip` (실제 `playBattle` 경로).
- **종국 패배(canLose=false)는 필드 BGM 을 되리지 않는다.** 전투 결과가 게임 오버로 이어지는 길에서
  `exitBattleAudio` 를 그대로 타면, 살아 있는 파티가 없는 게임 오버 화면 **아래에서** 탐험 BGM 이 다시 돈다
  (실측 A/B: 수정 전 게임 오버 시점 `field-of-dreams.mp3` volume 0.57 재생 → 수정 후 재생 트랙 0개).
  그 경로는 채널만 멈추고 세션 기록만 필드곡으로 되돌린다(재시도·저장 해석이 같은 값을 본다).
  승리·도주·`canLose=true` 패배의 필드 복원은 그대로다. 계측:
  `scripts/qa/runtime/battle-title-bgm-handoff.probe.mjs` 의 `atGameOver`.
- **대상 목록도 커서를 옮기면 따라온다.** `setMenuCursor` 와 `cycleTarget` 은 `syncView()` 뒤 곧바로
  반환해서 메뉴의 `selected.scrollIntoView` 블록이 실행되지 않았다 — 6체처럼 스크롤포트(4행)를
  넘는 목록에서 커서를 옮기면 선택 행이 포트 밖에 남아 플레이어가 자기가 고른 적을 볼 수 없었다
  (실측: enemy-5/6 선택 시 `scrollTop 0`, 행 bottom > 포트 bottom → 수정 후 24px/48px 로 따라옴).
  `followTargetCursor()` 가 다시 그려진 선택 행을 `scrollIntoView({ block: "nearest" })` 로 당긴다.
  회귀: `test/battleDomKeyboard.test.ts` 의 "follows the cursor with the scroll port ..." · 계측:
  `scripts/qa/runtime/battle-target-scroll.probe.mjs`.

## Native event battle admission (2026-09-08)

- `project/battleAdmission.ts` supplies typed missing/empty-troop errors to the
  native editor and runtime constructor. Effective composition follows
  `enemyBattlers`: populated members win, otherwise legacy enemyIds apply.
  Hidden members count; an all-hidden encounter remains available for reveal
  events. The project loader separately normalizes an explicitly authored empty
  members array as authoritative; omit members for legacy enemyIds-only JSON.
- `commandBattle.ts` resolves variable targets explicitly. Valid trimmed string
  IDs and the existing numeric lookup remain compatible: truncate finite numbers,
  try 1-based position, then zero-based position (so 0 aliases the first troop),
  then the existing ID/suffix match. Invalid/missing values now throw instead of
  falling back to the unused fixed troop. The actual resolved troop still goes
  through runtime composition validation. No schema or migration was added.
- `playSceneBattle.ts` owns initialization, audio restoration and runtime cleanup
  across constructor, transition and mounted-host failure. Empty canonical or
  legacy monster-party mode reports missing starters/party members instead of
  returning escape or forcing defeat. Giving a starter permits a corrected retry.
- Foreground event failures report `runtime-error` and end that interpreter without
  resuming branches, subsequent commands or completion callbacks. Parallel failures
  retain the existing stopped-process policy until page/map reactivation; they do
  not repeatedly retry each frame. Action events can retry after correction, and
  a new command battle clears the previous error. Existing random/field callers
  also display typed admission errors rather than leaking their new rejections.
- Autorun keys are claimed only after dialogue readiness and an active scene.
  `PlayScene` waits for Phaser's `create` event when readiness occurs inside
  `create()`: Phaser sets RUNNING after that method returns. Otherwise synchronous
  invalid-variable errors look like shutdown cancellation and silently disappear.
  Cancellation remains null, never a battle outcome; stale rejections do not report
  into replacement sessions. Existing defeat and reward-writeback rules remain.
- The `runtime-error` notice is styled in shipped `runtime/playSurface.css`,
  not editor-only `core.part-1.css`. The old fallback was a static block below
  the scaled canvas (browser RED: y=960 in a 960px viewport). The scoped notice
  is absolutely positioned within crop bounds, inverse-scales its typography,
  wraps long IDs, and does not claim pointer/input ownership. The browser probe
  checks its viewport bounds, nonzero size/alpha, and actual menu after reveal.
- Result confirmation uses the same failure boundary for a synchronous exit
  transition factory/exit-method throw and an asynchronous exit rejection. The
  DOM has already latched resultSent, so escaping that callback would otherwise
  strand the battle promise and foreground lease. `battleResultTransitionFailure`
  mounts real battle DOM/runtime and exercises that callback through the event
  owner, including late rejection after cancellation/session replacement.
- Contracts: `eventBattleFailure`, `battleInitializationAdmission`,
  `npcScheduledBattle`, `npcBattleLifecycle`, `playSceneBattleCancellation`,
  `battleDefeatOutcome`. Exported-player probe and limitations: `testing.md`.

## Supported action authoring (2026-09-07)

2D tile action combat remains supported alongside turn-based combat; the old
deprecation warning and editor label were removed. `action-rpg` is authoring
metadata, not a runtime branch. Its preset enables `system.actionCombat` only,
and each intended map still requires `actionCombat: true`. The canonical
controls text comes from `player/keyBindings.ts` (`ACTION_CONTROL_BINDINGS`,
`ACTION_CONTROLS_GUIDE`) and the action guide NPC uses that same copy.
Enemy/graphic/troop/spawn prerequisites are validated before mutation, and
explicit spawn IDs make retries idempotent. Dodge and guard knobs exposed by
the tool use the existing config normalizer. None of this adds a combat engine.

## 적별 전투 표시 크기 (2026-09-06)

`battleFieldDom.enemyButton`은 해당 적의 `battleScalePercent ?? 100`을 100으로 나눈 값을 노드의 `--battle-enemy-scale`에 넣는다. RM 정면/측면은 `_rm2000.css`의 glass 공용 이미지 크기(다수 160×180, 단독 200×240), 몬스터 대치는 `_battlers.css`의 Pokemon 이미지 크기(148×148)에 곱한다. 부모 이동/피격 `transform`, 이미지 숨쉬기 `scale`, 사망/포획 애니메이션은 변경하지 않는다. 이름·HP 글자 크기와 맵 외형은 배율 대상이 아니다. 기본 100% 이하의 치수·진형은 그대로 둔다. 100% 초과는 `battleEnemyFit.ts`가 필드 논리 크기에서 좌우 16px·상단 32px·하단 24px를 뺀 영역에서 저작 발 앵커 위/좌우 공간에 이미지를 균일 축소한다. 경계 밖 발 앵커만 보정한다(2026-09-20). 저장된 요청 백분율은 그대로이고 `--battle-enemy-fit`만 표현용으로 추가한다. **큰 도트 시트(칸 128·192·256, 2026-11-04)**: 상자가 칸×2 라 100% 에서도 전장보다 클 수 있어 배율과 무관하게 맞춤을 잰다(칸×배율 > 96 일 때만 — 칸 96 이하 100% 이하는 예전처럼 레이아웃을 읽지 않는다). 위 한계는 적 무리 상자 위끝(안내 창 아래)이고, 통째로 들어갈 만큼만 발을 아래로 내린다(전장 아래 여백 24px·이름표 바닥 `enemyPlateFloors` 를 넘지 않는다). 1440×900·480×270 실측: 칸 128@100% 는 128 무대 px 그대로(fit 1), 칸 192·256 은 무대 높이가 허락하는 약 141 무대 px 로 통째 맞춘다. 세 스킨의 `--battle-enemy-base-width/height`가 기본 치수의 단일 원천이다. 이미지 width/height에만 요청 배율×fit을 곱하며 이름·HP는 축소하지 않는다. 이웃 배틀러와의 겹침 방지는 별도 진형 작업이다.

큰 보스 전투(2026-11-04): 도트 시트 칸이 `BIG_BOSS_PIXEL_CELL`(128, `battleFieldDom.ts`) 이상인 적이 하나라도 있으면 `syncEnemyGroup` 이 위치를 재기 전에 씬에 `data-battle-big-boss="true"` 를 단다(필드 위 전투 onField 는 달지 않는다). `_retro2003.css` 는 그 상태에서 스킨 노브 `--battle-stage-skin-inset-top` 을 56px → 8px(윗창 위끝)로 줄여 전장이 윗창 몫을 쓰고, `bigSheetFoot` 은 위 여백 32px 대신 적 무리 상자 위끝까지 쓴다. 윗창(`.battle-message-window`)은 원래대로 필드 위에 떠서 글이 있을 때만 보인다(빈 줄은 숨김). 명령·대상 고르기 단계(`data-battle-director-step` command·target)의 질문 줄은 아래 명령 메뉴·적 커서와 겹치는 정보라 큰 보스 전투에서는 윗창을 접는다 — 칸 128 골렘의 머리가 「카엘은 무엇을 할까?」 창 뒤로 들어갔다(1440×900). 도주 불가 안내(`data-battle-notice`)·기술 한 줄 도움말(`data-skill-hint`)은 그대로 뜬다. 아래 창(적 이름·파티·명령)은 그대로다. 위쪽에 늘 떠 있는 꾸미기(`boxesTop`·`mini` 파티, `top` 명령, 차례 줄, 영화 띠)는 예전 여백을 둔다. 칸 96 이하만 있는 전투는 표식이 없어 화면이 바뀌지 않는다. 128 을 넣은 근거: 1440×900 에서 숯덩이 골렘(128) 공격 칸의 머리가 윗창에 잘렸다. 테스트 `test/battleBigBoss.test.ts`.

단독 골렘 175% 회귀: 640×360 필드에서 200×240×1.75=350×420 이미지를 발 y≈290에 고정하면 top≈−130이라 머리가 잘렸다. 현재는 253.33×304, top32/bottom336으로 맞춘다. 100%는 200×240과 원래 발 위치를 보존한다. 기존 `syncBattleField`의 mounted render 경로가 매번 저작 진형과 CSS 기본 치수로 다시 계산하므로 fit이 누적되거나 HP 공개로 위치가 바뀌지 않는다. 화면 리사이즈는 기존 `bindBattleStageScale`이 고정 논리 무대 전체를 확대하므로 새 observer/타이머가 없다. controller의 기존 cleanup 그대로이며, 분리된 필드는 레이아웃이 생긴 다음 sync까지 계산하지 않는다.

`test/battleEnemyFit.test.ts`는 실제 `mountBattleScene`/runtime 경로에 측정된 논리 레이아웃만 주입해 175% clipping RED, 세 스킨 100% 보존·300% containment, 125% 발 앵커 유지, 다수 적 진형 보존, hit/HP 안정성, 필드 폭 변경 후 재계산, destroy 후 타이머 정리를 검증한다.

회귀는 `test/enemyBattleScale.test.ts`: 실제 정규화된 프로젝트→전투 엔진→DOM, Gen1의 선두 적 단독 표시, hit/idle 동기화 후 크기 유지, 출하 CSS 치수 선언을 검사한다. happy-dom은 calc 곱셈/`:where` 특정도를 정확히 계산하지 못하므로 CSS는 PostCSS로 선언을 검사하고, 실제 캐스케이드·사각형·동작 검증은 별도 `player.html` 런타임 QA에서 한다.

## Capture-only victory (2026-09-08)

Successful capture hides the target and sets its HP to zero. Outcome resolution must
therefore accept an empty visible-enemy list when the battle has captured participants;
a troop whose members were all hidden from the start still does not auto-win.
Other living visible enemies prevent victory, and captured enemies remain excluded
from EXP/gold/drop rewards. `test/monsterCollection.test.ts` and
`test/battleRuntimeDefects.test.ts` cover all three outcome distinctions.
Scripted nonlethal capture fixtures must control actor criticals and initial equipment,
not merely set the actor's attack curve or rely on a seeded roll.

## Event friendship and live level changes (2026-09-06)

`changeFriendship` snapshots only keys written by the battle, following the
relationship write-set contract. Returning victory, escape and permitted defeat
merge those keys into the captured session; nonreturning defeat does not.
Unrelated session friendship updates are preserved.

`changeLevel` updates the existing mutable battler and calls the existing derived
stat refresher. Current HP/MP, equipment and gauge are retained, with vitals
clamped when maxima decrease. The party HUD updates its existing level node.
The reward bridge copies battler vitals before writing the final event level,
class, and growth state, then refreshes derived maxima without healing. Promotion
lineage and permanent skills transfer as authoritative state, never replayed reclass.

Contracts: `battleEventRepairState.test.ts`, `battleEventRepairHud.test.ts`.
Shipping-player QA: `node scripts/qa-event-command-repairs.mjs --scenario battle-state`.
The VX Ace skin intentionally hides maximum-vital text; screenshots show the
level/current vitals, while DOM/session observations verify the maxima.

## Sequential battle event completion (2026-09-08)

The existing choice frames/API remain intact. `snapshot.eventPause` adds typed
`wait` (`ms`), `inputWait` (`variableId?`), and `text` (body/speaker/face/settings/
autoAdvance/emotion) requests. `resumeEventPause(id, response)` accepts only the
matching kind/id; input responses additionally require an integer key code 0-19.
Stale, duplicate, mismatched, and cancelled responses cannot run a tail.

All native/M2 common calls and troop-page calls retain their frames at these
boundaries. Strict queues/RNG/extra actions and gauge progress stay frozen until
acknowledgement. The sequencer first drains preceding action facts, then schedules
each authored wait separately at its unscaled duration (including reduced motion,
AUTO, and skip speed). Waits no longer pre-execute their tails or become deferred
strict timeline entries. Zero/negative durations continue immediately.

The player uses its real abortable `DialogueUI.showText`; every page must complete.
Face changes are battle-local, including clearing. Text/choices inherit captured
settings and subsequent battle-local changes. Only authored settings changes enter
the returning event write-set: victory/escape/canLose defeat apply them; cancellation
and nonreturning defeat do not. Transparent dialogue owns the message surface only
after earlier beats drain, hiding the old battle director text underneath.

`headlessBattleSnapshot` explicitly bypasses wait/text presentation in balance,
scene, and walkthrough simulations, but throws `BATTLE_EVENT_INPUT_REQUIRED` at
choices/inputWait. Scene/walkthrough reward bridges pass `canLose` so returning
defeat preserves executed event mutations rather than silently discarding them.

Focused contracts: `battleEventSequentialWait`, `battleEventDialoguePresentation`,
`battleEventSequentialHost`, `battleEventTextHost`, `battleEventSimulationInput`,
`battleEventWaitAudio`. Shipping QA extends `scripts/qa-event-command-battle-flow.mjs`
with `--case sequential --port <owned-port>` (optional `--pass`); observations are
read-only and gameplay uses real keyboard input through player.html/export shim.
Evidence and final-browser infrastructure limits:
`output/evidence/event-command-completion/battle/VERIFICATION.md`.

## Battle-event continuation and cancellation (2026-09-06)

Battle execution remains synchronous between input boundaries. `battleEvents.ts`
retains the page scan and per-call frame stacks for native/M2 common calls and
M2 troop-page calls. A choice exposes `snapshot.eventChoice` and phase
`eventChoice`; only `resumeEventChoice(request.id, index)` runs a branch. Invalid,
stale, duplicate, or disposed responses do nothing. `-1` selects an authored
cancel branch only; mapped-option cancellation is resolved by the dialogue UI.
No browser/input host means no implicit first option. Empty saved choices log
unsupported and continue without inventing a branch.

`gameOver`, `killPlayer`, M2 abort and forced escape short-circuit all event
callers and remaining pages. The first terminal wins. Gauge resumes only its
post-action epilogue; strict retains its already-sorted queue, extra-action
count, RNG decisions, and round timeline boundary. A terminal completes only
the executed strict prefix. Wait/text/inputWait now use the sequential contract above.

The sequencer drains preceding timeline facts before requesting input, remains
busy while choices are open, and consumes only appended facts after resumption.
`playSceneBattle` supplies the existing stage `DialogueUI.showChoices` host;
battle keyboard/AUTO/skip handlers yield ownership. Choice signals, hide, and
replacement remove listeners and settle cancellation rather than selecting the
cancel branch. Result presentation is never overwritten by event diagnostics.

`BattleRuntime.cancel()` disposes execution without an outcome. Player-side
`playBattle` returns `null` on cancellation, not defeat/escape. `PlayScene` owns
its abort controller before lazy import and aborts on shutdown, destruction,
and session replacement. DOM destruction also settles the pending battle;
transition destruction settles its waits. State/rewards/autosave commit once,
after cancellable exit/reveal completes, to the captured session only.

Synchronous balance/scene/walkthrough simulations throw/report
`BATTLE_EVENT_INPUT_REQUIRED` instead of exhausting ticks and fabricating defeat.
They do not provide an automatic choice policy. Simulation project-mode flags
are restored in `finally`.

Contracts: `battleEventRepairFlow`, `battleEventChoiceHost`,
`playSceneBattleCancellation`, and `battleEventSimulationInput` tests, plus the
existing strict/sequencer/active-slot/wait/defeat suites. DOM tests use real
runtime/sequencer/dialogue and a controlled clock; they are not evidence of
shipping-player browser QA. That acceptance check uses `player.html` and the
export-store shim, never the editor shell.

## 전투 명령 custom CSS (2026-09-05)

`battleCommandDom.commandPanel`은 프로젝트의 `system.battleCommandCss`를 `mountBattleCommandCss`로 마운트한다. 내부 생성 scope 속성이 각 패널의 메뉴/버튼/라벨/포커스·disabled 상태만 겨냥한다. 패널이 재생성될 때 스타일도 함께 제거되며 타이틀·대화창·편집기 셸에는 적용되지 않는다. 하위 메뉴와 대상 선택도 같은 범위다. 파서는 8,000자 이하의 제한된 시각 속성만 허용하며 URL·CSS 변수·at-rule·임의 선택자를 거부한다. 실패한 스타일은 실행하지 않고 기본 스킨을 유지한다. 검증은 `node scripts/qa-battle-command-css.mjs`로 편집기 저작 후 별도 player.html 하네스에서 수행한다.

## 빈 페이지와 실행 빈도 계약 (2026-09-05)

`battleEvents.ts`는 빈 `commands`를 부작용 없는 페이지로 실행한다. 과거의 첫 적/첫 상태 암묵 적용 폴백은 제거했다. 상태를 부여하려면 실제 명령을 저작해야 한다.

`span:"turn"` 자체가 라운드당 최대 1회 실행을 보장한다. `moment`는 평가마다 실행 가능하며 기존 turn/onRound/everyRound/actorTurn/enemyTurn 조건의 라운드 제한도 유지한다. `runOnce`는 명시 boolean이 우선이고 생략 시 `span === "battle"`가 기본이다. 따라서 `runOnce:false`를 undefined로 바꾸면 안 된다.

적 HP 조건의 `enemy-N`은 N번째 편성 슬롯이다. 동일 몬스터가 두 번 출전해도 슬롯별 HP를 판단한다. 기존 몬스터 레코드 ID 조건은 첫 일치 배틀러를 가리키는 호환 동작을 유지한다. `enemyTurn`은 기존 레코드 ID 의미를 유지한다.

`troopBattlePageTools.ts`의 반복 방지 검증도 turn span을 안전한 라운드 주기로 인정한다. 저작 도구는 실행할 명령을 요구하므로 빈 페이지를 거부하지만, 이미 저장된 빈 페이지가 런타임 부작용을 일으키지는 않는다. HP 조건은 도구에서도 그룹 범위의 슬롯 참조를 허용한다.

검증: `test/monsterBattleAuthoringContract.test.ts` (빈 페이지, span/runOnce 조합, 반복 평가, 슬롯별 HP 및 저장 왕복), `test/troopBattlePageTools.test.ts`.


Battle rules, turn flow, damage, rewards, battle events, snapshots, monster collection, and Gen 1 rules.

For real-time action combat on action maps (`system.actionCombat` + `map.actionCombat`), see **`openwiki/runtime-action-combat.md`**.

### 체공 배율 채널과 착지 눌림 (2026-08-30, PR #297)

체공은 이제 위치(lift) 외에 **배율 두 채널**을 더 쓴다 — 속도에 비례하는 스쿼시/스트레치와
체공 높이에 비례하는 원근(최대 0.35, 4타일 게이트, 착지 시 정확히 1로 닫힘). 그림자 페이드는
고정 2타일이 아니라 **이번 비행의 시작 높이**를 기준으로 정규화하므로(`characterShadow.ts`),
128px 낙하가 하강 전체에 걸쳐 자란다. 단 `SHADOW_FADE_LIFT_PX` 하한이 있어 32px 미만으로
저작된 낙하는 옛 곡선을 쓴다.

**연속 체공 함정.** 착지 눌림은 `HOP_SQUASH_MS` 동안 트윈으로 살아 있는데, 경로는
`!scene.playerHop` 이면 **다음 프레임에 바로** 다음 체공을 시작한다(`playSceneMovement`).
그래서 눌린 동안에도 기준 배율을 `scene.characterHopScales` 에 **남겨 둔다** — 지우면 다음
체공이 캐시 미스로 눌린 값을 읽어 영구 기준으로 굳고 남은 맵 동안 캐릭터가 찌그러진다.
트윈을 끊는 것만으로는 부족하다(스프라이트가 눌린 값에 그대로 머문다). 시작에서 트윈도
끊어 새 체공의 배율과 동시 기록되지 않게 한다. 계약 테스트는
`test/characterHopChainedScale.test.ts` 이고, 두 장치를 각각 지우면 각각 실패한다.

감소 모션에서는 눌림·먼지가 함께 빠지므로 이 경로 자체가 없다.

## 지원 전투 시스템은 둘뿐이다 (2026-08-28, 스킨 부분은 2026-09-25 개정)

- **측면 스킨 = 도트 측면 뼈대 위의 창 모양 (2026-10-01).** 측면 스킨 여섯(`rm2003` 유리 · `octopath` 먹빛 · `chrono` 청람 · `bravely` 세피아 · `ff` 코발트 · `goldensun` 금갈색)이
  retro2003 과 같은 `motionStyle: "retro"` · `scenery: "layered"` · `hudTemplate: "rows"` · 배치 `RETRO_SIDEVIEW` 를 쓴다. 도트 연출·겹 배경·상태 오라·HUD 칸 CSS
  (26~28·`_retro2003.css`)는 스킨 id 대신 루트 `data-battle-motion="retro"` 에 걸리고, TS 분기(`battleFieldDom` 배지·적 chrome·파티 시트, `webExportAssets`,
  `battlerPlacements` 의 적 구역·수동 진형)도 `motionStyle === "retro"` 로 판정한다. 창 색은 `_retro2003.css` 루트의 `--retro-*` 변수(기본 청색)이고
  `_retro-themes.css` 가 스킨 id 마다 그 변수만 바꾼다. 그래서 측면 스킨을 골라도 도트 연출이 빠지지 않는다. 링·얇은 줄 HUD(`_glass-variants.css`)는 이제
  쓰는 스킨이 없다(정면은 줄·얼굴 카드). 옛 측면 배치 `SIDEVIEW` 와 측면 수동 배치의 「x>150 → 고전 진형」 규칙은 등록 스킨에서 더 타지 않는다.
  새 창 색을 더하려면 레지스트리에 측면 스킨을 넣고 `_retro-themes.css` 에 변수 블록 하나를 쓴다. 증거: `verify-shots/battle-ui-default/themes.sh`.
- **전투 화면 꾸미기 `system.battleLook` = 스킨과 별개 축 (2026-10-01).** 색만 바꾸는 스킨으로는 「파란 각진 판」에서 벗어날 수 없어서(사용자 불만)
  화면 **모양**을 따로 뗐다. 정본 `src/project/battleLook.ts`. 저장 모양은 `{ preset?, 칸… }` — 프리셋 12종(`pixel` 기본·생략 · `line` · `teal` ·
  `pattern` · `ink` · `gold` · `parch` · `icons` · `veil` · `soft` · `pop` · `cinema`) 위에 칸별 덮어쓰기. 칸: 파티 `party`(rows·compact·cards·
  boxesTop·boxesBottom·mini·tilt) · 명령 `command`(corner·actor·top·fan·keys·icons) · 전장 `field`(band·full) · 창 `window`(고전 창 pixel·line·teal·pattern /
  현대 창 ink·gold·parch·veil·soft·pop·bare) · `font`(생략 = 창 꾸밈 기본 글꼴, 고전 창은 프로젝트 픽셀 글꼴) · `accent`(#rrggbb) · `turnOrder` ·
  `enemyNames` · `letterbox` · `light`·`dust`·`vignette`·`blur`(0~2) · `grade`. **정규화가 프리셋과 같은 칸을 지운다**(`normalizeBattleLook`) —
  그래서 프리셋을 바꾸면 그 프리셋 값이 따라오고, 편집자가 바꾼 칸만 남는다(`patchBattleLook` · `battleLookForPreset`).
  DOM: `battleDom.ts` → `player/battleLookDom.ts` 의 `applyBattleLook` 가 루트에 `data-battle-window` · `data-battle-window-family`(retro|modern) ·
  `data-look-party|command|field|turns|names|letterbox` 와 `--battle-look-font` · `--battle-look-accent` · `--look-*` 를 심고, CSS 만으로 못 만드는 겹을 붙인다:
  필드 안 `.battle-look-fx`(빛내림·먼지 18개·가장자리·위아래 흐림, z 1 = 배틀러 아래), 루트의 영화 띠 두 장, 차례 순서 줄 `.battle-turn-order`
  (`syncBattleTurnOrder` — 살아 있는 배틀러를 게이지/민첩 순으로 정렬한 **지금 값**이지 규칙 엔진 예측이 아니다). 모양은 전부
  `battle-skins/_battle-look.css`(같은 DOM·격자를 속성 하나 더 많은 선택자로 덮는다). 처음엔 임시 생성기로 펼쳤지만 생성기는 저장소에 없다 — 이 CSS 가 정본이니 손으로 고친다.
  **함정 셋:** ① 루트가 grid 라 `position:absolute` 자식의 포함 블록은 **그 자식의 grid-area** 다 — 옮기는 창·명령·차례 줄은 `grid-area: 1/1/-1/-1` 를
  줘야 무대 좌표로 놓인다(안 주면 명령 창이 2행 기준으로 화면 밖에 나갔다). abspos 도 grid 정렬을 받으므로 `align-self:start` 없이는 세로로 늘어난다.
  ② `_rm2000.css` 의 명령 목록은 4행 스크롤포트(`max-height: 4*행`)라 루트 명령을 세로 한 줄로 세우면 다섯째가 잘린다 — 코너 밖 배치는 루트에만 `max-height:none`.
  ③ `화면 끝까지`(field full)는 배틀러 기하를 건드리지 않으려고 배경·배틀러 무리 높이는 1행 그대로 두고 배경을 `-webkit-box-reflect` 로 아래에 비춘 뒤
  흐림·어둠 판(`.battle-field::before`)으로 덮는다. 명령 화살표 이동은 원래 기하 기반(`moveMenuCursor`)이라 마름모·아이콘 줄에서도 그대로 맞는다.
  **④ 아래 띠를 창이 다 덮는 배치 (2026-11-13, `battleLookFillsBand`).** `field: band` · `command: corner` · `party: rows`(명령 창 + 파티 줄 목록 — 기본 프리셋의 «아래 두 창»). 위 상자(`boxesTop`)도 고르기 화면은 덮지만 목록 상태를 확인하지 않아 넣지 않았다. 확인 빌드의 실제 Sonnet 판(주인공 혼자 · 장소 배경 그림)에서 `teal` 프리셋(full · compact · actor)은 아래 1/3 이 빈 그러데이션이었고
  명령 창이 화면 한가운데 떠서 아이템·스킬 목록이 적과 이름표를 가렸다. 파티 7 × 명령 6 = 42가지를 band 에서 찍어 보면: `compact`·`cards`·`boxesBottom`·`mini`·`tilt` 는
  주인공 혼자일 때 띠의 반 이상이 비고, `top` 은 안내 띠·차례 초상과 겹치고, `actor`·`keys`·`fan` 은 배틀러 위에 뜨고, `icons` 는 파티 줄을 덮는다.
  **조수가 자동으로 입히는 모습**(`project/uiLook.ts` `uiLookBattle`)은 이 배치만 쓴다 — 프리셋에서는 창 겉판·글꼴·무대 연출만 가져온다. 저자가 자료집에서 손으로 고르는 프리셋 12종은 그대로다
  (full 배치의 빈 띠는 엔진 쪽에 남은 결함이다 — 동료가 여럿이고 배경이 넓은 그림이면 덜 드러난다).
  **도트 측면 전투(`motionStyle: "retro"`)에만 걸린다** — 정면 유리 HUD 는 꾸밈을 안 받는다(_battle-look.css 의 선택자 364개가 전부 측면 배치 DOM 기준).
  (같은 날 정면 스킨 삭제로 아래 갈아타기 규칙도 지웠다 — 꾸밈이 안 보이는 스킨은 이제 pokemon 뿐이고 경고 한 줄만 남는다.) 옛 규칙: 정면 스킨 위에서 꾸밈을 고르면 측면 스킨으로 같이 갈아탄다(2026-10-02, `sideSkinForBattleLook` — rm2000·미설정 → rm2003, 다른 정면 → retro2003,
  측면·pokemon 은 그대로): 자료집 프리셋 카드·칸 변경, 경고 줄의 「측면 스킨으로 바꾸기」 버튼, 조수 `set_project_settings`(같은 호출에서 `uiStyle` 을
  직접 주면 그 정면 스킨을 두고 요약에 「주의」만 남긴다). 회귀 `test/battleLookFrontSkin.test.ts`, 화면 `verify-shots/battle-look/front-switch/`.
  편집: 자료집 시스템 탭 「시작 설정 → 전투 화면 꾸미기」(`editor/panels/databaseBattleLook.ts`) — 프리셋 갤러리(그림은 `public/assets/battle-look/<id>.jpg`,
  실제 런타임 프로브 축소판이라 **칸을 바꾼 결과는 그림에 안 나온다** → 「전투 테스트」 버튼이 시작 적 그룹/아무 적 그룹으로 실제 전투를 연다),
  칸별 선택(프리셋 값엔 「· 프리셋」 꼬리), 「사용자 설정」 배지와 되돌리기. 조수: `set_project_settings` 의 `battle.look`(preset 을 주면 바꾼 칸을 버리고
  갈아탐, 칸만 주면 덮음, 틀린 값은 거절). 명조 `myeongjo`·둥근 고딕 `rounded` 는 번들이 아니라 시스템 글꼴을 차례로 찾는다(없으면 serif/sans 로 떨어짐).
  비치는 창에서 명령 창 밑 적 이름 창이 보이던 것 → 대상 고르기(`director-step="target"`)에도 숨기고, 명령이 코너 밖이면 늘 숨긴다.
  증거: `verify-shots/battle-look/sheet-*.jpg`(12종 × 명령·스킬 목록·대상·행동 4장면, `probe.mjs --skin retro2003 --system '{"battleLook":{"preset":"gold"}}' --out verify-shots/battle-look/gold`), 편집기 `verify-shots/battle-look/editor/`.
  썸네일 재생성: 프로브 `t1500.png` 를 (32,24)-(992,744) 로 잘라 256×192 JPEG. 회귀: `test/battleLook.test.ts`.
  **조수가 스스로 고르게 하기 (2026-10-02):** 처음엔 도구 한 줄 설명·첫 제작 지시 어디에도 이 칸이 없어 조수가 어떤 게임이든 기본 「도트 창」으로 두었다.
  ① 프리셋마다 `mood`(어울리는 분위기)를 두고 `battleLookMoodGuide()` 가 `id(라벨)=분위기` 한 줄을 만든다 — `battle.look.preset` 설명과 첫 제작 지시가 같은 글을 쓴다.
  ② `set_project_settings` 한 줄 설명에 「전투 화면 꾸미기(battle.look — 전투창 디자인·전투 UI …)」를 넣어 자연어 승격(`capabilityEscalation`, 낱말 일치 20점)이
  「전투 화면 바꿔줘」「전투창 디자인」「전투 화면을 화려하게」에 이 도구를 붙인다. ③ `welcomeBattleLookLine()`(editor/welcomeGenrePresets.ts)이 모험 JRPG 첫 제작
  (기획 있음·없음)과 턴제 전투를 말하는 자유 문장에 「톤에 맞는 프리셋을 고르고, 정면 스킨이면 측면 스킨으로 바꾼 뒤 고르라」를 붙인다(측면 스킨 id 는 레지스트리에서 뽑는다).
  몬스터 대치 장르(정면 `pokemon`)에는 붙이지 않는다. 회귀: `test/battleLookAssistant.test.ts`. 실측(qa:game gen, gemini-3.8-flash, 각 1회): 고치기 전 main 에서 영웅 광산 JRPG·어두운 복수극은 꾸미기를 안 건드렸고
  동화풍은 「화려한 금테」(톤 불일치)를 골랐다. 고친 뒤 영웅 광산 → gold(+붉은 강조색), 어두운 복수극 → ink(+금색 강조색), 동화풍 → parch. 셋 다 측면 스킨 retro2003.
  각 4판 확장(2026-10-02): 고치기 전 12판 중 2판만 꾸밈을 건드림 → 고친 뒤 끝까지 간 판 거의 전부가 톤 맞는 프리셋. 같은 시험에서 조수가 고른 강조색이
  두 CSS 결함을 드러냈다: ① 양피지 창(parch) 선택 줄 글씨를 강조색으로 칠해 밝은 강조색(#ffcc44)이면 「공격」이 안 보였다 → 글씨는 늘 `--look-text`,
  강조색은 선택 줄 바탕(26% 섞음)·마름모에만. ② 영화 띠 아래 장이 z 30 이라 줄 목록 파티의 마지막 줄을 덮었다 → 아래 띠만 `z-index: 2`(창 밑), 위 띠는 그대로.
  계획→실행 이음매에서 실행 턴이 0편집으로 끝나던 중단은 `src/ai/piAgent/planExecution.ts` — `openwiki/editor-ai-panel.md` 참조.
  **함정 — 분위기 글에 「현대·모던」 금지.** 분위기 짝은 첫 제작 지시(task)에 그대로 실리는데, `requestsModernMap`(src/ai/modernTilesetPolicy.ts)이 task 전체에서
  「현대」를 찾아 PAW 전용 게이트를 켠다. veil·soft·pop 분위기에 「현대」가 있던 동안 판타지 JRPG 첫 제작 24판 중 22판에서 맵 타일 쓰기가 2~7번씩 거절됐다
  (「현대 맵 '토끼 마을'에는 … Pixel Art World 칩셋만」). 회귀: `test/battleLookAssistant.test.ts` 의 현대 맵 판정 칸.

- 지원 규칙은 **RM식 턴제** (`system.battleModel` 미설정 또는 `"rm2k3"`, 기본값)와 **포켓몬식** (`"gen1"`)이다. 표시 방식은 **도트 측면**(`retro2003` 기본 + 창 모양만 다른 측면 스킨 여섯)과 **몬스터 대치**(`pokemon`)다(2026-10-02, 정면 `rm2000` 삭제). 규칙 모델과 표시 스킨은 별개다.
- **(2026-10-02 삭제됨 — 정면 스킨 없음, 기본은 retro2003. `battle-frontview` 시나리오도 지웠다.)** 기본 `rm2000`은 적만 필드에 세우고 아군은 이름·HP·MP 상태창으로 표시한다(`partyFacing: "hidden"`, `showAllySprites: false`). 2026-09-03 연출 추가 때 들어간 뒷모습 파티를 2026-09-06 사용자 요청으로 복구했다. 미설정·`classic`·명시적 `rm2000` 모두 같은 경로다. 측면 `rm2003`의 아군 전투 시트와 `pokemon`의 후면 스프라이트는 유지한다. 회귀: `test/battleFieldAllySprite.test.ts`; 출하 화면: `npm run qa:runtime -- --scenario battle-frontview`.
- **스킨 id 이력 (2026-09-03):** 기존 정면 스킨 `rm2003`을 `rm2000`으로 개명한 뒤, 같은 날 `rm2003`을 별도 측면 스킨으로 되살렸다. 현재 `resolveSkinId("rm2003") === "rm2003"`이며 옛 별칭 `classic`만 `rm2000`으로 간다. 등록 스킨은 12종이다. 두 스킨은 `_rm2000.css`의 유리 HUD를 `family: "glass"`로 공유하고 측면 배치는 `_rm2003.css`가 담당한다. 사용자 노출 라벨은 「유리 창 · 정면 필드」와 「유리 창 · 측면 필드」이며 타사 제품명은 쓰지 않는다(`test/detsukuruBrandStrings.test.ts`).
- **스킨 12종 전부 활성 (2026-09-25).** 2026-08-28 에 지원 종료였던 9종(`octopath`, `chrono`, `bravely`, `dragonquest`, `ff`, `mother`, `goldensun`, `mv`, `vxace`)은
  각자 CSS 파일을 버리고 **유리 뼈대(family glass)의 변형**으로 되살렸다. 이유: 전투 개선이 활성 3종에만 들어가, 2026-09-25 출하 player 촬영에서
  9종 대부분이 이름표·HP 바가 겹치고 명령창이 깨져 있었다. 스킨은 이제 세 값의 조합이다.
  - **구도** `layout`(루트 `data-battle-layout`): `frontview` → `_rm2000.css`, `sideview` → `_rm2003.css`. 두 시트와 `05-poses-motion.css` 의 구도 규칙은
    스킨 id 가 아니라 `[data-battle-skin-family="glass"][data-battle-layout=…]` 로 스코프한다. 배치는 `battlerPlacements.ts` 의 `FRONTVIEW`/`SIDEVIEW` 공유 객체
    (`BATTLER_PLACEMENTS[id] === BATTLER_PLACEMENTS.rm2000|rm2003`). `showAllySprites` 는 구도가 정한다(측면만 true). `firstperson`/`active` 구도는 쓰지 않는다.
  - **HUD** `hudTemplate`(`data-battle-hud`): `rows`(기본 줄) · `boxes`(얼굴 카드: 심야·금갈색) · `ring`(얼굴 둘레 HP 링: 청람) · `minimal`(표면 없는 얇은 줄: 먹빛·세피아).
    CSS 는 `battle-skins/_glass-variants.css`. 링은 `syncBattleParty` 가 행에 심는 `--battle-hp-pct`·`data-hp-state` 를 읽는다.
  - **색** `themeVars`: rm2000·rm2003 을 뺀 스킨은 `_glass-variants.css` 가 `--battle-window-*` → `--rm-floor/card/hairline…` 별칭으로 흘려 넣는다.
    검은 창·코발트 창은 흰 테두리·각진 모서리. 배경 보정은 `--battle-backdrop-filter`.
  - 지운 파일: `_octopath/_chrono/_bravely/_dragonquest/_ff/_mother/_goldensun/_mv/_vxace/_hud-templates.css`(약 1,500줄). 스킨별 ATB 가속
    (`battle/runtime.ts`, chrono 1.18 등)과 전환 연출(`_transitions.css`)은 유지한다.
  - `isDeprecatedBattleSkin`·`(지원 종료)` 드롭다운 경로는 남아 있다(지금은 해당 스킨 없음). 드롭다운 순서는 `ACTIVE_BATTLE_SKIN_IDS`(기본 셋 → 정면 → 측면).
  - `test/fixtures/battleEnemyFeetRatios.json` 의 9종 항목은 해당 구도(rm2000/rm2003) 실측값의 사본이다 — 필드 기하가 같아졌기 때문이다.
- 코드 권위자: `src/battle/skins/registry.ts` (`ACTIVE_BATTLE_SKIN_IDS` / `listActiveBattleSkinIds()` / `isDeprecatedBattleSkin()`), 저작 표면은 `src/editor/panels/databaseSystemView.ts`, 계약 테스트는 `test/battleSystemDeprecation.test.ts`.

## Roguelike run boundary (2026-08-24)

- Battle entry copies `session.roguelikeRun` into the battle-event read snapshot, so troop forks/pages may evaluate `run` conditions consistently with map events.
- `runControl` is intentionally unsupported in troop command execution in Phase 1 and is classified runtime-partial there. Run lifecycle mutations belong to map/common events until an explicit battle-result bridge is designed.

## 연계기 · 위치 범위기 · 기술 포인트 (Chrono Trigger 계열, 2026-09-26)

세 필드 모두 **값이 있을 때만 저장**한다(없는 옛 프로젝트·세이브는 동작·바이트 그대로).

- **연계기** `SkillRecord.comboActorIds`(2~4명 `COMBO_MAX_ACTORS`, 시전자 포함). 판정 단일 권위는 `battleActorSkillFailure`(`src/battle/battleSkillUse.ts`) —
  런타임 명령 적법성·전투 메뉴·자동 전투가 같은 함수를 쓴다. 동료 전원이 참전·생존·행동 가능·침묵 아님·MP 충분이고
  **준비**(gauge: 게이지 100 / strict: 이번 라운드 미명령)여야 한다. 연계 멤버는 따로 배우지 않아도 목록에 뜬다(`comboSkillIdsFor`),
  동료가 참전하지 않으면 숨고 준비 안 됨이면 사유와 함께 비활성. 사용 시 각자 `mpCost` 소비, 동료 게이지 0 + gauge 사이클 행동 처리,
  strict 는 동료의 대기 명령을 지운다. 위력·명중은 시전자 능력치. 대사는 `A·B의 연계기 — 기술명!`(battleDirectorDom `commandLine`).
- **위치 범위기** `SkillRecord.area {shape: circle|line, radius}`(전투장 px). 단일 대상 스코프(enemy/ally)에서 주 대상이 정해진 뒤
  `areaTargets`(`battleTargetResolver.ts`)가 같은 편 생존 배틀러를 더한다 — circle 은 battleX/battleY 유클리드 거리, line 은 |dy| ≤ radius/2.
  아군 명령·적 AI 실행·적 AI 효용·자동 전투 점수가 모두 이 함수를 쓴다. 좌표는 트룹 `members[].x/y`(>150 은 진형으로 재배치됨 주의).
- **기술 포인트** `EnemyRewards.tp` → `BattleRewardsSnapshot.tp`(트룹 합계). `ActorLearnedSkill.tp`(배우 전용, 직업·종족 습득표에는 없음)가 있으면
  **레벨만으로는 배우지 않고** 누적 TP ≥ tp 이고 level 도 채워야 배운다(`computeTechPointLearning`, `battleLevelUp.ts`). 승리 시 살아남은 보상 대상이
  TP 를 받아 `PlaySession.actorTechPoints` 에 쌓이고(`applyBattleRewardsToSession`, 레벨업 뒤) 배운 기술은 `actorSkillIds` 로 들어간다.
  결과 화면은 `rewards.techLearned` 미리보기로 「기술 포인트 +N」「○○ 기술 습득」 행을 띄운다. 세이브는 `actorTechPoints` 를 저장·복원한다.
- 저작: `upsert_skill` 의 `comboActorIds`·`area`, `upsert_enemy` 의 `rewards.tp`, `upsert_actor` 의 `learnedSkills[].tp`(없는 배우·인원 수·반경·음수 TP 는 ToolError).
- 검증 증거: `node scripts/runtime-qa.mjs --scenario ct-techs`(`scripts/qa/runtime/ct-techs*.m*`), 헤드리스 TP 는 `scripts/qa/runtime/ct-techs-tp.mts`.

## CT 감사 후속 — 연계기 해금·합체 능력치·Active/Wait 설정·필드 위 배치 (2026-10-15)

- **연계기 해금** `SkillRecord.comboRequires [{actorId, skillId}]`: 그 배우가 그 기술을 **배운 상태**여야 메뉴에 열린다(`comboLockedBy`·`comboSkillIdsFor(…, party)`는 못 채운 연계기를 숨기고, `battleActorSkillFailure` 는 `comboLocked` 로 거절한다). 판정 참가자 `BattleComboParticipant.skillIds` 는 장비 부여 기술까지 합친다. 값이 비면 조건 없음(옛 프로젝트 불변).
- **합체 능력치** `SkillRecord.comboCombinedStats:true`: 피해·치유 계산 동안만 시전자의 공격력·마력을 연계 참가자 전원 합으로 바꾼다(`applySkillHit` 래퍼, 끝나면 원복). 기술 위력은 낮게 잡는다. **`comboSwitchId`**: 연계기가 발동하면 전투 이벤트 상태의 스위치가 켜진다(세션으로 되돌려 쓰여 이후 이야기 분기). 타임라인 엔트리에 `comboActorIds` 가 실려 표시 계층이 참가자 전원에게 모션을 줄 수 있다(합체 모션 자체는 아직 없다 — 참가자는 선다).
- **Active/Wait** 필드 메뉴 「대기 ON/OFF」는 이제 실제로 읽힌다: `PlayerPreferences.atbMode`(장치 설정, 세이브 밖) > `system.atbMode`(저작) > wait. `playSceneBattle` 이 `createBattleRuntime({atbMode})` 로 넘기고 런타임 `snapshot().atbMode` 가 전투 DOM 의 `data-battle-atb-mode`·메뉴 중 시간 진행을 정한다. 다음 전투부터 적용된다. (2026-10-23: 「대기」 화면 자체가 스위치다 — 목록에서 고르는 순간이 아니라 그 화면의 행에서 Enter 로 바꾸고, 화면을 열기만 해서는 값이 바뀌지 않는다. `status-menu-wait-toggle`. 예전에는 화면을 열 때 토글되고 화면 안 Enter 는 「선택할 수 없습니다」로 거절됐다.)
- **필드 위 전투 배치** `onFieldEnemyPoint`: 트룹 `members[].x/y` 가 모두 있으면 무게중심을 심볼 발밑에 두고 나머지를 24단위=한 칸으로 환산해 저작 배치대로 세운다(없으면 한 칸 간격 가로줄). 아군은 주인공·동료 스프라이트 자리가 정본이고, 동료가 겹치거나 모자라면 주인공 등 뒤로 엇갈려 선다(`onFieldPartyPoint`).
- **걷기 칩이 없는 종**(박쥐·늑대 …)도 `place_field_enemy` 심볼이 된다: 전투 도트 그림(`generated-enemy-*`)을 정지 그림으로 쓴다(다른 그림으로 대체하지 않는다, 걷기 애니메이션 없음).
- **필드 배경(`battleBackdrop:"field"`)** 도 스냅샷 전에 주인공·동료·시비 건 적 스프라이트를 투명하게 한다(`hideOnFieldSprites`) — 안 그러면 같은 캐릭터가 배틀러와 필드 그림에 두 번 보인다.
- `simulate_battle {useSkills:true}`: 아군이 자동 전투 AI(기술·회복·연계기)로 행동하고 `data.skillUses` 에 기술별 횟수가 나온다. 기본은 통상 공격+회복약.
- 검증: `scripts/qa/runtime/ct-*.scenario.mjs`(ct-vehicle 제외)가 다시 돈다 — 원인은 `vite-node/vite-node.mjs`(v6 에서 `dist/cli.mjs` 로 이동), 투명 심볼 그림, 스킬 칸 커서 방향, retro 스킨의 적 좌표 접힘(x≥34·y 92..142)이었다.

## 전투 자원 · 감정 · 장비 부여 (JRPG 레인 L3, 2026-09-27)

전부 **system 에서 켤 때만** 동작하고 값이 있을 때만 저장한다(정규화가 기본값·꺼짐을 생략). 옛 프로젝트는 스냅샷에 게이지 필드조차 없다.

- **리미트** `system.limitGauge {enabled,label?,takenRate?=100,dealtGain?=5}` → 아군 `MutableBattler.limitGauge`(0~100).
  맞으면 `받은 HP / 최대 HP × takenRate` 만큼, 명중시키면 `dealtGain` 만큼 찬다. `SkillRecord.limitSkill` 은 100 일 때만 쓰고(`limitNotReady`) 쓰면 0.
- **기력(제2 자원)** `system.resource2 {enabled,label?,max?=100,start?=0,dealtGain?=5,takenGain?=10}` → `MutableBattler.resource2`,
  `SkillRecord.resource2Cost` 로 소모(`insufficientResource2`). 이름이 tp 가 아닌 이유: 이 저장소의 TP 는 기술 습득 포인트(`rewards.tp`)다.
- **파티 공용 게이지** `system.partyGauge {enabled,label?,max?=100,gainPerHit?=10}` → `BattleSnapshot.partyGauge`. 아군→적 명중마다 차고
  `SkillRecord.partyGaugeCost` 로 추격 연계기가 쓴다(`insufficientPartyGauge`, `battleActorSkillFailure` 의 5번째 인자).
- 충전은 한 곳: `noteDamageHit`(runtime.ts) → `applyBattleHitGauges`(`src/battle/battleGauges.ts`). HP 피해가 0 이면 아무것도 안 찬다. 게이지는 피해 숫자·rng 를 바꾸지 않는다.
- HUD: `battleFieldDom` 배우 행에 `.battle-resource-gauge-{limit|resource2}`(role=meter), 파티 패널 끝에 `[data-testid=battle-party-gauge]`. 켠 자원만 그린다.
- **감정** `StateRecord.emotion {family,tier}` — 배틀러는 감정을 하나만 가진다. 같은 계열을 다시 걸면 한 단계 오르고(최고 단계에서 멈춤) 다른 계열은 바꿔 끼운다
  (`applyStateEffectsWithEmotion`, `src/battle/battleEmotion.ts`). `system.emotionCycle [{attackerFamily,targetFamily,multiplier}]` 은 속성 배율 칸에 곱해진다.
- **약점 추가 행동** `system.weaknessExtraAction` — 아군 공격이 속성 배율 > 1 인 적을 맞히면 그 적이 「쓰러지고」 공격자가 한 번 더 행동한다(행동당 1회).
  쓰러진 적은 제 차례(`executeEnemyAction`)가 오기 전까지 다시 추가 행동을 주지 않는다. gauge 는 `finishGaugeActorCommand`, strict 는 기존 추가 행동 큐 삽입을 그대로 쓴다.
- **장비 부여** `EquipmentRecord.grantsSkillIds` / `grantsCommand` → `EquipmentRuntimeEffects.grantedSkillIds/grantedCommands`. 스킬은 배우지 않아도 `battlerHasSkill` 로 적법,
  메뉴·자동 전투는 `battlerSkillIdsWithGrants`, 명령은 `battleCommandsForActor({grantedCommands})` 가 클래스 명령 뒤에 붙인다.
- **MP 소모 절반** `effectFlags.halfMpCost` 는 이제 살아 있다: `battleSkillMpCostFor` 가 `floor((cost+1)/2)` 로 적법성·소비·메뉴 표시를 모두 맞춘다.
- **장착 장비 제자리 강화** `ItemUpgradeRule.target: "equipment"` — from/to 가 장비 id. 누가 끼고 있으면 그 슬롯을 바로 바꾸고(같은 부위·슬롯 수용 검사), 아니면 가방 한 개를 바꾼다(`applyItemUpgrade`).
- 저작: 시스템 탭 「전투 자원」, 스킬 카드 「전투 자원」, 상태 전투 규칙 패널의 「감정 계열/단계」, 장비 카드 「장착 시 스킬·명령」, 생활·제작 업그레이드 「장비 강화」. AI 도구는 `set_project_settings.battle.*`·`upsert_skill`·`upsert_state`·`upsert_equipment`·`upsert_item_upgrade.target`.
- 테스트: `test/mgL3BattleGauges.test.ts`, `mgL3BattleGaugeHud`, `mgL3BattleEmotion`, `mgL3EquipmentGrants`, `mgL3BattleResourceEditor`.

## FF6 마석 성장 — AP 영구 습득 · 레벨업 보너스 · 전투당 1회 (2026-10-15, 작업자 A)

전부 **값이 있을 때만** 동작한다(없는 옛 프로젝트·세이브는 바이트 그대로). 순수 규칙은 `src/battle/battleEsperAp.ts`(미리보기·세션 정산이 같은 함수를 쓴다).

- **AP 영구 습득** — `EquipmentRecord.apGrants [{skillId, ap}]` + `apRate`(%, 기본 100). 적 `EnemyRewards.ap`(트룹 합계 → `BattleRewardsSnapshot.ap`)를 살아남은 보상 대상 전원이
  받아 **장착한 마석**의 apGrants 에 쌓는다(마석 몫 = max(1, round(AP × apRate/100)), 같은 스킬을 여러 마석이 가르치면 몫을 합하고 필요 AP 는 가장 낮은 값).
  필요 AP 를 채우면 스킬을 영구 습득한다 — `PlaySession.actorSkillIds` + `learnedViaAp`(배우별 기록)에 들어가 장비를 벗어도 남고, 진행치는 `actorApProgress[배우][스킬]` 에 남는다.
  `grantsSkillIds`(장착 중에만 사용)와 별개다: 이미 아는 스킬에는 쌓지 않고, 장착 부여로 쓰는 중인 스킬은 아는 것으로 치지 않는다.
  정산 `applyEsperApToSession`(`player/battleRewardsToSession.ts`, TP 정산 직후), 결과 미리보기 `computeApLearnedPreview`(runtime.ts, `rewards.techLearned[].viaAp`). 세이브 `actorApProgress`·`learnedViaAp` 저장·복원·검증(`saveSlots.ts`).
- **레벨업 보너스** — `EquipmentRecord.levelUpBonus {maxHpPercent,maxMpPercent,attack,defense,mind,agility}`. 장착한 배우가 레벨이 오를 때마다(올라간 레벨 하나당 한 번) 영구 보너스를 받는다:
  `computeActorLevelUp({equipment})` 가 `BattleLevelUpResult.equipmentBonus` 를 돌려주고(`*Gain` 에 이미 합산), `applyActorLevelUp` 가 `session.actorParamBonuses` 에 적립한다(Change Parameters 와 같은 저장소 — 장비를 벗어도 남고 전투·메뉴가 이미 읽는다). 퍼센트는 그 레벨의 **곡선 최대치** 기준.
- **전투당 1회** — `SkillRecord.oncePerBattle`. 쓰면 `skillCooldowns[id] = ONCE_PER_BATTLE_LOCK(1e6)`(라운드가 지나도 풀리지 않는다, 배틀러와 함께 사라짐). 라벨 「이번 전투에서는 이미 사용했습니다.」. `cooldownTurns:99` 근사를 대신한다.
- **장비 부위 도구** — `upsert_equipment_slot {slots:[{id,label,equipsAs?}], removeIds?}`. `EquipmentSlotRecord.equipsAs` = 그 칸이 대신 받아 주는 부위(유물 2칸: `relic_2.equipsAs="relic"`, `equipmentSlotAccepts` 가 읽는다).
  `upsert_equipment` 가 모르는 slot 이면 이 도구를 안내한다.
- 저작: 장비 탭 「마석 성장」 카드(`databaseEquipmentEsperFields.ts`)·적 탭 「마석 AP」·스킬 카드 「전투당 1회」. AI: `upsert_equipment`(apGrants·apRate·levelUpBonus, 모르는 스킬/키는 거절)·`upsert_enemy.rewards.ap`·`upsert_skill.oncePerBattle`·`upsert_equipment_slot`. 능력 색인 레시피 `esper-growth`.
- 증거: 헤드리스 프로브 `scripts/qa/ff6-fix-a-growth-probe.mts`(실제 도구 → 전투 → 세션 정산 → 세이브 왕복).

## 팀 교대 전투 (2026-10-15, FF6 수정 A)

**팀 = 교대 묶음이다. 한 번에 한 팀만 싸우고 나머지는 대기한다 — 동시 행동은 없다**(사용자 결정 옵션 A). 설정이 없으면 아무것도 달라지지 않는다.

- **저작:** `system.battleTeams: [{id,name,actorIds}]`(2~4팀, 한 배우는 한 팀만; `project/battleTeamModel.ts` 가 정규화), `system.teamSwapCost` / `TroopRecord.teamSwapCost` = `free | gauge | turn`
  (기본 `gauge`, 트룹이 시스템을 덮는다). 팀이 구성원 있는 2개 미만이면 팀 전투가 아니다. 팀에 없는 파티원은 첫 팀에 붙는다. 저장 변경 없음(전투 중 상태는 저장하지 않는다).
- **런타임(`battle/runtime.ts`, 순수 규칙은 `battle/battleTeams.ts`):** 시작 활성 팀 = 첫 전투원이 속한 팀. `switchCandidateActors` 는 **같은 팀** 대기 구성원만 — 다른 팀은 `performTeamSwap({kind:"teamSwap",targetTeamId})` 로만 들어온다.
  `ActorCommand` 합집합에는 넣지 않았다(대상·피해가 없는 팀 단위 명령이라 연출 `commandTarget`/`commandLine` 대상이 아니다) — `BattleRuntime.performTeamSwap?` 별도 입구이며 타임라인에는 기존 `switch` 한 줄(「전열을 교체했다.」)로 흐른다.
- **비용:** `free` = 들어온 팀 게이지 100(바로 행동) · `gauge` = 게이지 0(나간 팀 게이지는 어느 비용이든 유지하지 않는다) · `turn` = 게이지 0 + 적이 한 번 행동할 때까지 충전 정지(`teamResting`; `performEnemyTurn` 이 푼다).
  교대는 명령을 고르던 배우의 행동 슬롯을 쓴다(gauge 흐름). **strict**: 교대가 이 라운드 전체를 쓰고 물러난 팀의 다른 명령은 버려진다, 교대 뒤 적만 행동한다 — free·gauge 는 같고 turn 은 다음 라운드도 아군이 쉰다.
- **전멸 순환:** 활성 팀의 모든 구성원(대기 포함)이 쓰러지거나 행동 불가가 되면 `resolveOutcome` 끝에서 다음 살아 있는 팀이 자동으로 들어온다(`gauge`, free 는 free). **패배는 모든 팀이 쓰러졌을 때만**(`actors.every(...)` 는 원래 전원 기준이라 불변).
- **스냅샷:** 팀 전투일 때만 `teams[{id,name,actorIds,active,canSwapIn,alive}]`·`activeTeamId`·`teamSwapCost`. `reserveActors` 에는 다른 팀도 들어 있다(보상 정산이 전 파티를 본다).
- **화면:** `player/battleTeamSwapDom.ts` 가 루트 명령 메뉴에 팀별 「○○ 교대」 버튼(`actor-team-swap-<teamId>`)을 더한다. `battleCommandDom.ts` 는 import 1줄·`append` 1줄·`includeSwitch` 조건 1줄만 바뀌었다. `battleDom.ts` 의 `runTeamSwap` 이 시퀀서로 잇는다.
- **도구·편집기:** `set_project_settings` `battle.teams`/`battle.teamSwapCost`(모르는 키·겹침·1팀·없는 배우 거절, `[]` = 해제, 경고: 팀 없는 파티원·파티 없는 팀·strict), `upsert_troop.teamSwapCost`, 시스템 탭 「팀 교대 전투」 카드(`databaseBattleTeamsSection.ts`)·적 그룹 「팀 교대 비용」. 능력 색인 `battle-teams`.
- **한계:** 팀별 맵 분할 이동은 별개(이벤트 `storeParty`/`recallParty`). 교대 연출은 한 줄 문장뿐(그림 필요 없음). 몬스터 파티 전투·gen1 은 팀 전투를 쓰지 않는다.
- 증거: 헤드리스 프로브 `scripts/qa/ff6-fix-a-teams-probe.mts`(도구 거절 4 · 한 팀만 싸움 · 같은 팀 교체 · gauge/free/turn 비용 · 전멸 순환→전 팀 전멸에서만 패배 · strict · 팀 없는 프로젝트 불변).

## FF6 전투 특수 효과 — 스케치 · 폭주 · 대열 섞기 · 강제 교대 · 좀비 · 트랜스 (2026-10-15, 작업자 A)

전부 **값이 있을 때만** 동작한다. 새 효과 종류는 `SkillEffect` 합집합 끝에 붙었고 피해 공식에서는 피해 0 의 support 로 접힌다(`battleSpecialEffects.ts` `isSpecialSkillEffectKind`).

- **스케치**(`{kind:"sketch"}`) — `applySkillCast` 가 hitRate 를 굴린 뒤 대상 적의 `skillIds`·행동 표 기술 중 하나(`sketchableSkills`: 스케치·폭주·무작위·청마법 습득 제외)를 골라 `castPickedSkill`
  (흉내 `randomSkillFrom` 과 같은 함수)로 **시전자 능력치**로 쓴다. 그린 기술의 MP 는 내지 않는다.
- **폭주**(`{kind:"rage", enemyIds?}`) — `beginRage` 가 몬스터 하나를 골라 `MutableBattler.rageEnemyId` 에 새기고 `state_rage`(`forcedAction:"rage"`)를 건다. 이후 그 배우는 명령 메뉴 없이
  (`berserkAttackCommand` → `rageCommand`: gauge 로 준비됨·메뉴 도중·strict 라운드 시작 세 경로 모두) 몬스터 행동 표 한 줄을 골라 자동 행동한다. 폭주 명령은 **MP·PP·파티 게이지·HP 대가를 내지 않는다**
  (`rageActive` 이고 자기가 배운 기술이 아닐 때). 상태를 풀면(정화) 폭주도 끝나고, 전투가 끝나면 사라진다(`removeOnBattleEnd`). 후보: `effect.enemyIds` 가 있으면 그것, 없으면 `PlaySession.actorRageEnemyIds[배우]`.
  목록 적립: 폭주 기술을 아는 배우가 있는 전투에서만 `BattleRewardsSnapshot.rageEnemyIds`(쓰러뜨린 몬스터 레코드 id)가 실리고 `applyRageEnemiesToSession` 이 폭주 기술을 아는 **살아남은** 배우에게 더한다(배우당 64종).
  세이브 `actorRageEnemyIds`(`saveSlots.ts` 저장·복원·검증, 없으면 키를 쓰지 않는다). 목록이 비면 「폭주할 몬스터를 아직 모른다」 안내만 하고 상태는 걸지 않는다.
- **대열 섞기**(`shuffleParty`)·**강제 교대**(`forceSwitch`) — 적(또는 어느 편이든)의 기술. 배우 편이 대상일 때만 작동한다. 섞기는 활성 배우의 **자리 순서**와 앞/뒤 열(`MutableBattler.row` 는 이제 가변)을 뒤섞고,
  교대는 살아 있는 예비 배우 한 명과 `switchActiveActor`(타임라인 `switch`)로 바꾼다. 예비가 없으면 「교대할 동료가 없다」. 자리에서 빠진 배우의 strict 라운드 명령은 `drainStrictActions` 가 버린다
  (`activeActorIds.includes` 검사)이고, gauge 의 열린 메뉴는 `restoreMenuAfterEnemy` 가 거둔다. 예비 배우가 있으려면 트룹 `activeSlots` 가 파티 수보다 작아야 한다.
- **좀비**(`StateRuntimeEffects.invertHealing`, 기본 상태 `state_zombie`) — `invertsHealingForStates`. 회복 스킬(`applySkillHit`)·회복 아이템(`applyItemRecovery`)의 **HP** 회복은 같은 양의 피해가 되고
  (타임라인 `damage`), 재생 틱(`runStateUpkeep`)은 지속 피해처럼 HP 1 아래로 깎지 않는다. MP 회복·부활 기술은 그대로다. 이미 쓰러진 대상은 바뀌지 않는다.
- **트랜스**(리미트 게이지 + `StateRuntimeEffects.grantSkillIds`) — 새 런타임 게이지는 없다. `system.limitGauge` 가 받은 피해·가한 타격으로 차고, `limitSkill` 기술이 `transformResourceId`·배율·`grantSkillIds`
  를 가진 상태를 건다. `grantedSkillIdsForStates` + `syncStateGrantedSkills`(상태가 바뀔 때마다)가 그 기술을 전투 기술 목록에 더했다가 상태가 풀리면 자기가 더한 것만 걷어 낸다(배운 기술은 불변).
- **블리츠·검기·룬·분석·적 반격** — 새 코드 없이 기존 기능으로 된다는 것을 헤드리스 프로브로 증명했다: `inputSequence`(성공 ×2 > 입력 없음 > 실패 ×0.5, 입력 창은 `battleDom` 의 `openInputPrompt`),
  `chargeTurns`(명령 직후 피해 0·`charging` 예고 → 발동), `battleGimmick: absorb`(마법 피격 흡수), `scan`(분석), `EnemyRecord.reactions`(물리 피격 직후 적 반격).
- 증거: `scripts/qa/ff6-fix-a-effects-probe.mts`(실제 도구 → 실제 전투 → 세션 정산 → 세이브 왕복).
- 아트 필요 목록(미작성 — 3/4 관문 미보정): 마기텍 아머 전투 그림, 제국 병사 전투 그림, 폭주 몬스터 모습 전환(지금은 상태 오라만).

## Chrono Trigger 전투 엔진: Active ATB · 상태 · 반격 · 자동 부활 · 적 이동 · 승리 포즈 · 필드 배경 (2026-09-26)

전부 **값이 있을 때만 저장**한다(정규화가 기본값을 생략). 옛 프로젝트는 바이트·동작 그대로다.

- **ATB 방식·속도** `system.atbMode?: "active"|"wait"`(기본 wait), `system.atbSpeed?: 1..8`(4 = 기존, 작을수록 빠름 — `atbSpeedMultiplier`, 1 = ×1.45, 8 = ×0.4, 스킨 가속과 곱한다).
  Active 는 **gauge 흐름에서만** 켜진다. 런타임 `tick` 이 `actorCommand`/`targetSelect` 국면에서도 `tickDuringMenu` 로 적 게이지를 채우고
  적만 차례를 받는다(메뉴 주인이 아닌 아군은 게이지만 찬다). 적 행동 뒤 `restoreMenuAfterEnemy` 가 메뉴(대상 선택이면 살아 있는 후보로 좁힌 선택)를 되돌리고,
  메뉴 주인이 쓰러지거나 행동 불가가 되면 명령을 거둔다. 표시 계층 `battleDom` 의 200ms 틱이 메뉴 중에도 `tick` 을 부르고, 그렇게 적이 움직이면
  `battle-scene[data-battle-enemy-acted-during-menu="true"]` 를 남긴다. `data-battle-atb-mode` 로 방식이 보인다. 저작: `set_project_settings battle.atbMode / battle.atbSpeed`.
- **상태 런타임 효과**(`StateRuntimeEffects`, `battleStates.ts`):
  - `freezesGauge`(스톱): 충전 배율 0 — `nextReadyBattler` 는 배율 0 배틀러에게 차례를 주지 않는다. `canBattlerAct` 도 false 라 strict 에서는 행동 불가.
    gauge 사이클 계수(`markGaugeActionCycle`)는 멈춘 배틀러를 기다리지 않고, 사이클이 닫힐 때 멈춘 배틀러의 상태 처리(자연 회복)를 한 번 돌린다.
  - `physicalDefenseMultiplier` / `magicDefenseMultiplier`(프로텍트/실드): `defenseMultiplierForStatesByKind(project, target, "attack"|"mind")` 가 공용 `defenseMultiplier` 에 곱한다.
    통상 공격(아군·적)과 `applySkillHit` 이 스킬의 `effect.statistic` 으로 고른다. 예측·gen1 경로는 공용 배율 그대로다.
  - `forcedAction: "attackRandom"`(버서크): gauge 는 차례가 오면 명령 없이 무작위 적 통상 공격(`berserkAttackCommand`), strict 는 라운드 시작 때 그 명령을 대기열에 넣는다(`queueBerserkStrictCommands`), 적은 `chooseEnemyAction` 이 무작위 아군 통상 공격을 고른다.
  - `elementRates`: 활성 상태의 등급이 레코드 등급을 덮는다(나중에 걸린 상태가 이김, `stateElementRateOverride`). `elementMultiplierFor` 만 읽는다.
  - 저작: `upsert_state` 의 `runtimeEffects` 에 위 필드.
- **반격** `EnemyRecord.reactions?: { trigger: "physical"|"magic"|속성 id; skillId("" = 통상 공격); chance }[]`. 아군의 피해 타격이 **살아 있는** 적에게 명중하면
  (`applySingleActorAttack`·`applySkillHit` → `queueCounter`) 첫 번째로 맞는 반응 하나를 예약한다(타격당 최대 1회). 행동의 모든 타격이 끝난 뒤
  `drainCounters` 가 차례 밖에서 `executeEnemyAction` 으로 쓴다 — 게이지·행동 사이클은 건드리지 않는다. 대상은 때린 배우(없으면 기본 표적).
  타임라인 `counter` 엔트리(대사 「○○의 반격! — 기술」) 뒤에 피해 엔트리가 온다. 반격은 반격을 부르지 않는다(적→아군). 저작: `upsert_enemy.reactions`(trigger·skillId·chance 를 도구가 검증).
- **자동 부활** 장비 `effectFlags.autoRevive?: 1..100`(최대 HP %). 여러 장비면 최댓값(`EquipmentRuntimeEffects.autoRevive`). `resolveOutcome` 첫머리의
  `applyAutoRevives` 가 전투당 배우 1회 되살린다 — 전멸 판정보다 먼저라 패배를 막는다. 타임라인 `revive`(amount = 되살아난 HP), 시퀀서가 회복 피드백으로
  원장(`battlePresentation`)의 쓰러짐을 걷는다. 저작: `upsert_equipment.effectFlags.autoRevive`(0~100 정수, 0 = 해제).
- **적 이동** m2 `m2-218-move-enemy` fields `{target: "enemy-N"|적 id, x, y, durationMs?}`(카탈로그 모던 행, 전투 전용 → 피커 2탭 「전투」, troop 컨텍스트 full)
  와 행동 `EnemyActionPattern.moveTo?: {x, y}`(행동 직전 이동, 400ms). 둘 다 `moveBattler` 로 `battleX/battleY`(위치 범위기가 읽는 값)와 `authoredX/authoredY`
  를 같이 바꾸고 `moved {durationMs, sequence}` 를 단다. 타임라인 `move`. 표시(`resolveEnemyRowPositions`)는 moved 적만 자동 진형·충돌 회피를 건너뛰고
  `resolveSkinEnemyPosition(…, autoAlign=false)` 좌표에 세우며, `.battle-enemy[data-battle-move-sequence]` 의 left/top 트랜지션(`--battle-move-ms`)으로 미끄러진다.
  좌표계는 트룹 `members` 와 같다(측면 스킨 y 는 ×2/3). 저작: `upsert_troop_battle_page` commands 의 m2Command.
  **카탈로그 규모가 125 → 126** 이다 — `test/m2EventCommandCatalog.test.ts`·`test/m2RuntimeSupportCompleteness.test.ts` 의 125 고정값과
  `test/fixtures/m2AliasCoverage.json`·M2 표면 기준선에 새 행이 반영돼야 한다(이 변경에서 테스트는 돌리지 않았다 — 감독자 게이트 몫).
- **승리 포즈** `BattleBattlerPose` 에 `victory`. 승리 결과면 살아 있는 아군 스냅샷이 `victory`(쓰러진 아군은 dead). 칸은 `VICTORY_POSE_FRAME`(행 1 열 2)이고
  `POSE_FRAME` 에는 넣지 않았다(시트 계약 테스트가 POSE_FRAME 칸마다 그림을 요구한다). 기존 생성 시트는 그 칸이 비어 있어 `battleFieldDom.victoryFrameFor` 가
  시트 URL 당 한 번 칸을 실측하고 비었으면 idle 칸을 그린다(`data-battle-pose-frame="victory"|"idle"`). 노드는 `data-battle-pose="victory"`·`.battle-pose-victory`.
- **필드 배경** `system.battleBackdrop?: "field"`. `playSceneBattle` 이 진입 직전 Phaser `renderer.snapshot`(WebGL 버퍼가 비기 전 다음 프레임, 250ms 제한, 실패하면
  트룹 배경)으로 현재 필드 화면(주인공 주변 카메라 시야)을 jpeg dataURL 로 찍어 `mountBattleScene({ fieldBackdropUrl })` 로 넘긴다. `applyFieldBackdrop` 이
  `battle-backdrop[data-backdrop-source="field"]` 로 갈아끼우고, 전투 이벤트가 배경을 바꾸면(changeBattleback) 그쪽이 이긴다.
  **맵·무리 하나만 필드 배경으로**(2026-11-12): 맵 `battleBackground`(또는 무리 배경)가 `battle-scenery-field`(`FIELD_BATTLE_BACKGROUND_ID`,
  `databaseEnemyTroopRecordModel.ts`)면 프로젝트 설정이 기본이어도 그 전투만 같은 길로 간다 — `resolveBattleBackdropId` 는 그 id 를 그대로 돌려주고
  (`isFieldBattleBackdrop`), `playSceneBattle` 이 스냅숏을 찍고 필드 스프라이트를 숨기며, `syncBattleScenery` 는 겹 배경을 깔지 않는다.
  파일이 없는 내장 id 다(`generatedAssetResourceResolver` 내장 표에 null, 내보내기 은퇴 자원 검사에서 제외). 그 장소의 그림이 없을 때 다른 지형 그림 대신 쓴다
  (조수 v2 끝맺음 — `openwiki/assistant-v2.md` 「전투가 장소·파티에 맞는다」).
  진입은 **제자리 페이드**: `createSkinBattleTransition(…, inPlace=true)` 가 막대·소용돌이·스킨 커버를 빼고 180ms 어두워진 뒤 전투 UI 만 페이드 인
  (`battle-scene[data-battle-backdrop-kind="field"]`, 23-entry-exit.css). 필드 위에 전투를 직접 그리는 온맵 전투는 범위 밖이다. 저작: `set_project_settings battle.backdrop: "field"|"default"`.
- 검증 증거: `node scripts/runtime-qa.mjs --scenario ct-engine`(`scripts/qa/runtime/ct-engine*.m*`, 하네스에 `waitForStyleVar`·`repeatUntil` op 추가) —
  필드 배경 · 메뉴를 연 채 적 행동 · 물리 반격 · 자동 부활 · moveEnemy 뒤 렌더 좌표 · 승리 포즈. 헤드리스 수치는
  `scripts/qa/runtime/ct-engine-numbers.mts`(스톱 게이지 0 · 버서크 자동 공격 · 프로텍트/실드 계열별 피해 · 상태 속성 덮어쓰기 · 행동 moveTo 좌표).

## Battle rules & runtime
- Battle rules belong in `src/battle`; scene or DOM code should render/bridge them rather than becoming the source of truth.
- **전투를 시작하는 모든 재진입 경로는 `scene.running = true` + `setInputEnabled(false)` 를 직접 걸고
  `finally` 에서 되돌린다 (2026-08-28 실울).** 전투는 DOM 오버레이일 뿐이므로 Phaser 맵 장면은
  그동안에도 `updatePlayScene` 을 계속 돌린다. 잠금을 걸지 않으려면 전투 중 누를 화살표가 전투 커서와
  맵 이동을 동시에 조작하고, 걸음이 완료될 때마다 `maybeTriggerRandomEncounter` 가 다시 들어와
  `encounterAccumulator` 가 계속 쌓이며 전투가 겹쳐 시작된다.
  - 가드가 걸린 경로: `playSceneFieldSpawns.runFieldSpawnEventBattle`, `playSceneInterpreter.runCommands`
    (이벤트 `battleProcessing` 은 `runCommands` 의 가드를 보고 자기는 안 걸어준다),
    `playSceneMovement.runRandomEncounterBattle`.
  - `if (scene.running) return` 만 쓰면 재진입이 막힐 것으로 보이지만, 전투를 `void` 로 띄우면
    그 함수가 항상 자기 가드를 무효화한다. 회관: `test/encounterInBattleGuard.test.ts`.
  - `src/testing/sceneTestRunner.ts` 의 헤들리스 미러는 `runHeadlessBattle` 이 동기 루프라 구조상
    이 버그가 없다 — 거기에 `running` 을 드리지 않는다.
- Battle DOM is intentionally presentation-only and compact: render the field, message window, command / tool list, party status, target prompt/brackets, and result rewards without duplicating runtime predictions into extra analysis panels.
### 전투 화면 표현 · 전환 · 타임라인 · 연출 타이밍

- Battle presentation for the one authorable classic skin (`rm2000`, renamed from `rm2003` on 2026-09-03) is a **front-view field with a modern glass HUD**: enemies stand on the field, party battlers are not drawn (`partyFacing: "hidden"`, `showAllySprites: false`), the command card sits bottom-left (16px command icons on the root menu, pill cursor), the party card sits bottom-right (name + level badge + HP/MP gauges and tabular numbers in `--runtime-ui-font`, no pixel font; 1–2 actors get 48px two-line rows, 3+ actors 24px rows), cards are glass surfaces from the shared `--runtime-glass-*` tokens framed by `box-shadow` rings (the project windowskin is opted out with `--battle-window-skin-width: 0`), and the message banner is a top glass strip for intro/acting/impact only (hidden on command and result). Round 2 (same day): the single UI accent is amber (`--battle-accent: #f2c063` — cursor, active actor, ATB, confirm, critical popups); a turn chip on the command card names the acting actor (`battleCommandDom` stamps `data-actor-name`, the skin draws it with `attr()`), the strict-flow progress (`.battle-flow-status`) is a right-hand glass chip instead of a grid row; the HUD band shows the blurred battle backdrop through `.battle-scene::before` (`--battle-backdrop-url` mirrored onto the root by `syncSceneBackdropVar`); the skin's bottom fade lives on `.battle-field::before` so the shared hit/critical/victory/defeat flashes on `::after` (15-juice-capture-fx.css) are no longer suppressed; and actor damage in party-hidden skins anchors to the party card row (`showPartyRowDamage`: popup over the HP number + `is-hit` shake/tint for 480ms) instead of floating at the field origin. Enemy sprites are drawn opaque — no radial scrim, no `--battle-sprite-filter` brightness stack, and no `battle-target-pulse` (that animation toggled sprite filters on the selected target and read as transparency). Targeting is the corner reticle only. Window chrome comes from the project windowskin (`_windowskin.css`). Keep `src/player/battleJuice.ts` as the only juice/SFX helper for battle DOM. **전투 오디오는 자료집 → 시스템 → 시작 설정의 「전투 오디오」에서 고른다.** `system.battleBgmResourceId`(전투 BGM) · `battleVictoryMeResourceId`(승리 팡파레 ME) · `battleDefeatSeResourceId` · `battleEscapeSeResourceId`. 슬롯이 비면 런타임 폴백(스타터 전투곡 / 합성 팡파레 / RTP 붕괴·도주음). 승패가 나는 순간 `beginBattleResultAudio` 가 전투 BGM 을 끊고 저작 큐를 재생한다. 씬을 닫을 때 `exitBattleAudio` 는 필드곡을 되돌리거나 — 필드곡이 없으면 — 엔진의 전투곡을 실제로 멈춘다. 대상 선택에서는 메시지 창이 조준을 말하므로 하단 `.battle-target-prompt` 는 이 스킨에서 접는다. 표준 커맨드 라벨은 `battleCommandKindLabel` 이 프로젝트 용어를 쓴다. There is no in-field troop-title element (`.battle-title` was removed) — the intro banner `introDirectorState` announces the troop in the message window. Enemy troop coords that sit too far center (`x>150`) are recentered into a left-side formation in `enemyBattlers`. Front-facing skins must prefer each actor's authored `battleCharacterResourceId`; generic skin warrior/mage art is fallback-only, never actor identity. `BattleBattlerSnapshot` carries the authored battle resource plus the live session `faceResourceId` (a standalone 48×48 face graphic id — there is no face index any more), the rm2000 party card shows the face as a small rounded portrait when the actor has one (20px in compact rows, 40px in two-line rows). Damage feedback is scoped to the single impact beat: approach/recover beats explicitly clear it so one timeline hit creates one popup.
- Battle encounter transition lives in `src/player/battleTransition.ts` and is wired by `playSceneBattle.playBattle`: white double-flash → black blinds close (battle DOM mounts underneath) → blinds open into the intro (backdrop zoom-out, enemies slide in from the left, per `--enemy-index` stagger in `_rm2000.css`). Battle end fades to black, tears down, fades back to the field. Keyboard: Z/Enter confirm, **X/C/Escape are all cancel** one level at a time (target select → its originating skill/item submenu, submenu → command root), and arrows wrap while skipping native-disabled rows. A Korean or Japanese IME keydown arrives as `Process`; `keyboardEventKey` reads the physical key from `event.code` for the cursor, confirm, cancel, auto (F), and speed (Shift), including the tactics overlay. A syllable that is still being composed (`가` with `isComposing`, and no recovered code) is ignored. `battleDom.ts` owns one cursor model shared by root/submenu/target controls and keeps pointer, focus, cursor, and selected target synchronized across rerenders. A focused native button's Enter is left to the browser click path; the root/window handlers must not dispatch it a second time. The window fallback identifies root-originated events from `KeyboardEvent.composedPath()` (with a containment fallback), because target navigation may rerender and detach `event.target` before the same event finishes bubbling. The play-shell key handler in `player.ts` treats `battle-scene` as a modal overlay, so ESC/X during battle never opens the field status menu (RM2003 has no field menu in battle). The touch virtual pad is hidden while a battle scene is mounted (`.play-stage:has([data-testid="battle-scene"]) .touch-pad` in touchpad.css) so the d-pad cannot cover command buttons; battle commands are tapped directly. Message/result surfaces are live regions, AUTO/speed expose pressed state, and reduced-motion clamps sequencer delays to `min(ms, 250ms)` (reading time is kept) while CSS disables decorative movement and keeps damage popups static and visible.
- 배틀 씬 루트(`.battle-scene`)의 **불투명 배경은 씬 안에서 맵을 가린다**. 2026-09-20부터 host 전체는 추가 `.battle-stage`가 덮어 비율 차이로 생긴 여백도 가린다. 루트는 `background: #000` 이고 그 뒤에는 필드 Phaser 캔버스가 계속 살아 있으므로, 루트의 `background-color` 를 알파 색으로 애니메이션하거나 루트를 `translate` 하면 그대로 맵이 보인다(실측: `battle-flash-hit` 이 루트 알파를 0.055까지 내려 필드-HUD 4px 거터와 HUD 패널 사이로 마을 타일이 드러났다. 셰이크는 루트를 ±5.9px 밀어 같은 틈을 만들었다). 따라서 히트/크리티컬 플래시 색은 `15-juice-capture-fx.css` 의 `.battle-field::after` 자식 오버레이가 그리고, `battle-screen-shake` 는 `.battle-scene.battle-screen-shake .battle-field` 로 **필드 자식만** 흔든다(`04-anim-damage-layers.css` + `06-damage-flash-targeting.css` 의 `battle-field-shake`). 클래스 이름(`battle-flash-hit|critical|victory|defeat`, `battle-screen-shake`)은 `battleJuice.ts` / `battleAnimationDom.ts` 계약이라 그대로 유지한다. 회귀 잠금: `test/runtime/battle-flash-map.spec.ts`.
- Target authority is centralized in `src/battle/battleTargetResolver.ts`. The authored `SkillRecord.scope` (`self | ally | allAllies | enemy | allEnemies`) is preserved for actor and enemy casters; effect kind must not rewrite it. `self`/all-target scopes resolve immediately, while singular ally/enemy scopes require selection from living battlers on the resolved side. `BattleRuntime.selectTarget` / `setSelectedTarget` and `BattleTargetSelectionSnapshot.targetIds` / `selectedTargetId` are the generic API. `targetEnemyId` and enemy-only methods remain compatibility aliases; ally commands add `targetActorId` and actor target aliases without breaking old callers.
- Battle skill legality is shared through `src/battle/battleSkillUse.ts`: MP cost is `max(0, trunc(flat) + floor(maxMp * percentMax / 100))`, and missing, unlearned, or unaffordable skills are invalid. Direct runtime calls are no-ops for invalid skills; they must never silently become a basic attack. The skill menu uses the same check and exposes native `disabled` plus a reason in title/ARIA.
- `BattleSnapshot.timeline` is the canonical ordered, append-only presentation fact stream. It records actions, damage/healing, misses, captures, switches, state upkeep/add/remove, and incapacitated skips with monotonic sequence values; legacy `actionLog` remains for compatibility. Strict `roundLogs[].timeline` is the exact round slice, including setup upkeep before the first command and a terminal setup slice when outcome resolution ends the battle before command collection. A forced replacement continues that same strict round rather than resetting its timeline boundary. `battleSequencer.ts` starts its consumed cursor at sequence zero and plays every unconsumed pre/post snapshot fact exactly once, including immediate self/all-target commands, multi-hit attacks, and enemy advances. When an action produces a terminal result, its final timeline line remains for `BATTLE_RESULT_HOLD_MS` before the result panel replaces it.
- Battle presentation timing constants live in `src/player/battleSequencer.ts` and are consumed as sequencer `delay` values, not as CSS: `BATTLE_INTRO_MS = 1_200` (intro hold), `BATTLE_KILL_LINE_MS = 660` (kill line dwell), `BATTLE_RESULT_HOLD_MS = 900` (pause before `revealResult`). The result hold was 2_200 and stacked on top of the kill line to produce ~3.1s of dead air after the killing blow; keep the two together under ~1.7s. Intro CSS must settle inside `BATTLE_INTRO_MS`: in `src/styles/runtime/battle/02-intro-reveal.css` every intro animation adds `--battle-reveal-ms` (300ms cover) to its delay: ally `550ms` at `+60ms`, `.battle-enemy-list-panel` / `.battle-party` `420ms` at `+480ms` (ends 1200ms). Do not raise that panel delay — beyond it the panel pops in after the command host becomes visible.
- Generated battle effects (`generated-battle-anim-*`) use the catalog-owned 75ms frame interval in both battle DOM and map `showAnimation`; legacy/authored records retain `BATTLE_ANIMATION_FRAME_MS = 120`. `battleAnimationFrameDurationMs(record)` is the shared authority for playback, total duration, and flash/shake frame-to-ms conversion. Keep these consumers aligned or the visual frames, wait duration, and CSS effects drift apart.
- **생성 이펙트 시트는 384×384 프레임 · `sheet.assetScale` 0.5 다 (2026-09-03, 설계 `docs/superpowers/specs/2026-09-03-battle-effect-hires-design.md`).** 예전 96px 시트는 48 격자를 2배 복제한 것이라 무대에서 한 픽셀이 4 CSS px — 몬스터 배틀러(384px 원본, 밀도 1.6)의 1/10 밀도였다(`probe-battle-anim-frames.mjs --label=before` 실측 0.17). 지금은 밀도 1.33 으로 같은 급이다.
  - `BattleAnimationSheet.assetScale` = 시트 1px 이 차지하는 전투 논리 px. **없으면 2**(320 시대 RM 자산: EasyRPG RTP·Scarloxy). 정규화(`normalizeBattleAnimationRecord`)가 채우므로 저장물 마이그레이션은 없다. `battleAnimationPlayback.ts` 의 `battleAnimationSheetAssetScale / RmScale / Rendering` 이 유일한 파생 지점이다.
  - 런타임(`battleAnimationDom.animationCell`)은 **프레임 비트맵 크기에만** 시트 배율을 곱한다. 셀 오프셋 `cell.x/y` 는 시트 해상도와 무관한 RM px 라 계속 `BATTLE_ASSET_PIXEL_SCALE`(2) 로 환산한다 — 여기에 시트 배율을 곱치면 고해상도 시트의 오프셋이 1/4 로 준다(`test/battleAnimationSheetScale.test.ts`).
  - 축소해 그리는 시트(assetScale < 1)만 `data-rendering="smooth"` → `image-rendering: auto`. 픽셀아트 시트는 그대로 `pixelated`.
  - 편집기 미리보기 3곳(DB 애니메이션 스테이지·스킬 연출 카드·이벤트 showAnimation)과 맵 `showAnimation` 은 RM px 좌표계라 `RmScale`(assetScale/2 → 레거시 1, 신규 0.25)을 곱한다. 레거시는 픽셀 하나도 달라지지 않는다.
  - 생성기: `scripts/lib/effectSheet/raster.mjs`(SDF 안티에일리어싱 프리미티브, float 프리멀티 버퍼, over/add 합성) + `recipes.mjs`(코어·충격파·파편·번개·파티클·마법진·기둥·구름) + `effects/{impact,arcane,monster,utility}.mjs` 34 페인터. 페인터 좌표계는 **전투 논리 px(192 단위)** 라 해상도와 독립이고, 래스터 배율은 카탈로그 `frameWidth / 192` 가 정한다. 프레임 i 는 구간 **가운데** 진행도 `(i+0.5)/n` 으로 그린다 — 끝점 포함으로 뽑으면 p=0 첫 컷이 빈 화면이었다(실측 14종).
  - PNG 는 `pixelPng.writePng(..., { filter: "adaptive" })` + 6비트 양자화(`toStrip`). 글로우 그라디언트는 필터 없는 8비트로 두면 시트 한 장이 1MB 에 가깝다(실측 956KB → 320KB). 34종 합계 약 6.9MB — 몬스터 idle 스트립 한 장(117~346KB)과 같은 급이고, 웹 내보내기는 참조된 시트만 복사한다. 기본 필터는 바꾸지 않았다(다른 생성기의 커밋 바이트 재현성).
  - 전체화면 이펙트(arcane-nova·summon-portal·meteor-fall)는 카탈로그 `cellZoom: 200` 으로 셀 zoom 200 → 무대 384 논리 px 를 덮는다. 나머지는 100.
  - 계약 테스트 `test/generatedEffectSheets.test.ts` 는 slug 당 **한 번** 렌더해 캐시한다(384px 한 장 0.5~3초, 34종 약 30초). 가장자리 2px 띠 알파 < 8 검사가 잘림을 잡는다 — 밖에서 들어오거나 나가도록 의도한 9종(번개·빛기둥·투사체·잎·운석·칼바람·음파·돌진·흡수)만 `EDGE_ENTRY_EFFECTS` 에 이유와 함께 예외다.
  - 시각 증거: `node scripts/qa/probe-battle-anim-frames.mjs --anims=<id,...> --label=<name>` 이 `qa-back-battler.html` 하네스로 실제 전투 화면에서 **가짜 시계**(`page.clock`, 반드시 `pauseAt`)로 프레임마다 한 장씩 찍는다(`verify-shots/battle-anim-overhaul/<label>/<anim>/frames.png`, `metrics.json` 에 밀도). `battle-anim-compare-sheets.mjs` 가 before/after 병치와 34종 카탈로그 시트를 만든다. 픽스처(`editor-authored-demo-v3.json`)의 `anim_heal`/`anim_magic` 은 저작된 3프레임 레거시 레코드라 번들 수렴이 덮지 않는다 — 회복·마법 이펙트를 보려면 `anim_gen_*` id 를 쓴다.
- A normal actor `attack` must attach a `BattleAnimationSnapshot` to the same timeline entry as its damage/miss. `normalAttackAnimationId()` resolves the authored visual in this order: actor `unarmedAnimationId` when no weapon is equipped → effective class `animationId` → actor `unarmedAnimationId` fallback → `skill_attack.animationId`. This is separate from the skill execution path; do not assume the Attack command calls `applySkill`. Double/all attacks attach one animation per hit so the sequencer can play every impact.
- Every generated effect owns one catalog `sound { frameIndex, resourceId }`. `defaultBattleAnimationRecords()` merges sound, flash, and shake that share a frame into one `BattleAnimationTiming`, because battle DOM and map `showAnimation` consume one timing per frame. Do not nest sound under flash: effects such as `earth-spike` require impact audio without a flash.
- Battler display names are disambiguated in one place: `disambiguatedBattlerName(battler, peers)` in `src/player/battleCommandDom.ts` appends ` 1` / ` 2` only when two peers share a name, and returns the bare name otherwise. It is the single source for the HUD row, target button, target label, damage messages (`battleDirectorDom.ts` `impactLine`), and defeat lines (`battleSequencer.ts`); pass `snapshot.enemies` for an enemy target and `snapshot.actors` for an ally. Because it can produce digit-final names, `hasBatchim` in `src/util/josa.ts` reads a trailing arabic digit as its Korean pronunciation (1/3/6/7/8/0 have batchim, 2/4/5/9 do not) so a defeat line renders `슬라임 2를`, not `슬라임 2을`. Covered by `test/josa.test.ts`.
- AUTO command choice belongs to `BattleRuntime.chooseAutoCommand()` / `src/battle/battleAuto.ts` and uses the session-injected RNG, never DOM `Math.random()`. Policy order is forced switch → useful recovery → affordable damaging skill → basic attack → defend; AUTO does not consume items. Enemy AI likewise filters illegal/ineffective skills, scores useful actions and targets (including HP utility), and calls RNG only when the best score is tied. In type-chart games the damaging-skill score also adds `power × type/STAB multiplier / 2000` (capped below 1) so a rounding tie at low levels (resisted grass move 4 vs neutral normal move 4) goes to the move the chart favours instead of a coin flip; integer damage differences still win (2026-10-29: the sim AI picked resisted moves ~10% of turns, making the 80% balance checks pessimistic).
- Equipment `effectFlags.doubleAttack` repeats the authored attack pass and `effectFlags.attackAll` expands each pass to every living opponent; combining them yields one ordered timeline fact per hit. Multi-target items apply to every resolved target but consume one inventory unit per command.
### 커맨드/대상 메뉴 기하와 글자 가시성 계약

- 커맨드 메뉴는 **고정 행 높이 + 내부 스크롤**이다. 행 높이는 `.battle-scene` 의 `--battle-command-row-height`(기본 23px, `battle/10-compact-hud-stage.css`) 하나로 결정되고, 루트 메뉴·서브메뉴·대상 메뉴가 모두 `grid-auto-rows: var(--battle-command-row-height)` 를 쓴다(`battle/11-compact-hud-row.css`, `battle/17-sprint-a-polish.css`, `battle-skins/_rm2003.css`). 행을 `1fr` 로 늘리는 옛 규칙(`repeat(5, minmax(0,1fr))`, 서브메뉴 `minmax(0,1fr)`, 대상 메뉴 `minmax(30px,auto)`)으로 되돌리지 말 것 — 항목 수에 따라 행이 늘었다 줄었다 했다(실측: 루트 22.9px vs 서브메뉴 12px vs 대상 30px). 넘치는 목록은 메뉴가 `overflow-y: auto` 로 스크롤하고, 키보드 커서는 `battleDom.ts` 의 `scrollIntoView({ block: "nearest" })` 로 따라간다.
- **뒤로(`actor-command-back`)/취소(`battle-target-cancel`) 버튼은 메뉴의 마지막 항목이다** — `.battle-command-panel` 의 형제로 두지 말 것. 패널 그리드 템플릿은 두 행(`minmax(0,1fr) auto`)뿐이라 세 번째 자식이 암시적 행을 만들고, 그 행이 남은 높이를 전부 가져가 메뉴 행(`1fr`)이 **0px 로 굶었다**(실측: `grid-template-rows` 가 `0px 13.5px 106.5px`, 메뉴 `clientHeight 0` / `scrollHeight 238` → 목록이 스크롤도 안 되고 박스 밖으로 흘렀다). 포켓몬 스킨의 뒤로/취소 규칙도 `.battle-command-menu >` 경로를 쓴다(`battle/19-adversarial-review-3.css`).
- **글자 가시성 계약 (2026-08-28): 행 높이는 그 행의 라인박스보다 커야 하고, 스크롤포트 높이는 행 피치의 정수배여야 한다.** 둘 중 하나만 어겨도 글자가 잘린다. 실측으로 확인한 함정들:
  - **행 내용 상자 < 라인박스** → 행마다 넘치며 아랫행에 겹치고, 마지막 행은 스크롤포트 경계에서 세로로 반 잘린다. rm2000(당시 rm2003) 은 라벨을 20px 로 올리는 늦은 재지정(라인박스 24px)이 23px 행(테두리 2px×2 → 내용 19px)에 안 들어가 전 국면이 깨져 있었다. 그 재지정을 삭제해 상위 기본값 16px(라인박스 19.2px)로 돌리고 행을 24px(내용 20px)로 뒀다. **글자를 키우려면 상자도 같이 키워라.**
  - **행 여백도 내용 상자를 깎는다.** `.battle-command` 는 세로 여백 0(`padding: 0 8px`), 대상 행도 같다(`padding: 0 12px`). 행은 이미 고정 높이 + `align-items: center` 로 정렬된다. 이 두 규칙은 **각각** 존재하니(대상 행 선택자가 더 구체적이라 공용 규칙을 덮는다) 한쪽만 고치면 증상이 그대로 남는다.
  - **피치 = 행 높이 + `gap`** 이므로 rm2000 은 커맨드/대상 메뉴 모두 `gap: 0` 이다. 간격이 남으면 어떤 정수배로도 포트를 나눌 수 없다.
  - 포트 높이는 `max-height` 가 아니라 **트랙을 직접** 고정해 맞춘다: `.battle-command-panel { grid-template-rows: calc(5 * var(--battle-command-row-height)) auto }`. rm2000 대상 국면은 프롬프트를 접고 `calc(4 * ...) auto` 다(다른 스킨은 여전히 `auto calc(3 * ...) auto`). `max-height` 는 가용 트랙이 상한보다 작으면 조용히 무효가 된다(실측: `1fr` 이 120px 를 주어 5.71행 → 마지막 행 82.5% 잘림). 패널 `row-gap` 은 4px — 공유 기본값 24px 로는 키 안내 트랙이 2px 로 굶어 `Z 확인 · X 취소` 가 83% 잘렸다.
  - 서브메뉴 행은 이름과 `MP n` 을 **한 줄**에 둔다(flex, 상세는 `flex-shrink: 0`). 세로로 쌓으면 24 + 13 = 37px 가 20px 내용 상자에 못 들어가 MP 가 통째로 사라진다.
  - **잘라내야 할 땐 식별 정보를 마지막에 남긴다.** 대상 행이 생략부호로 이름 끝을 지우면 동명 적의 구분 순번(`초원 슬라임 1/2`)이 사라져 대상을 못 고른다. 명령 레일을 232px 로 넓혀 저작 이름이 잘리지 않게 하고, 대상 프롬프트는 생략부호 대신 줄바꿈을 한다.
  - **파티 HUD 도 같은 산식이다.** `.battle-actor-status` 는 42px 상자에 이름행·수치행·HP/MP 바·ATB 게이지를 다 담아야 해서, 14px 수치(상자 22.5px)를 18px 이름행 안에 넣으면 `Lv`/`HP`/`MP` 숫자가 통째로 밀려난다. 기본 스킨만 멀쩡했고 나머지 11개 스킨이 이 한 가지로 스킨당 200여 건씩 냈다. 계산: 수치·레벨 12px, 수치행 `line-height: 1`(숫자·라틴만 다룬다), 이름행 `line-height: 1.125`(=18px — 한글 받침 때문에 1 은 금지), 스탯 바 4px, 게이지 8px, `gap: 0`.
  - 계측 하네스: `npm run qa:runtime -- --scenario battle-text`(출하 경로 player.html, 국면별 PNG + 판정 JSON)와 12스킨 전수 스윕 `node scripts/qa/battle-text-audit.mjs [--skins a,b] [--long-labels]`. 판정 산식은 순수 함수 `classifyInkGeometry`(`scripts/lib/battleTextAudit.mjs`)에 있고 `test/battleTextAuditGeometry.test.ts` 가 박는다. 기하는 `Range.getBoundingClientRect()` 로 재는데, 씬이 `transform: scale` 로 축소돼 마운트되므로 `clientHeight` 같은 논리 px 만 보면 화면 실측과 어긋난다.
  - 판정은 **세 갈래를 구분**한다: `clipped`(`overflow: hidden` 밖 — 영구), `sliced`(스크롤포트 경계에 걸침 — 반 잘려 그려진다), 스크롤로 도달 가능(결함 아님). 이걸 섞으면 커서가 데려오는 행을 결함으로 올리고 실제로 반 잘린 행은 놓친다(초판이 그랬다). 도입부 릴 애니메이션 중의 `opacity: 0`/0×0 과 `.defeated` 적(죽으면 `battle-death-fade` 가 `forwards` 로 0 에서 멈춘다)은 연출이므로 세지 않는다.
  - **알려진 한계**: 다른 요소에 **가려진**(occluded) 글자는 이 하네스가 판정하지 못한다. `elementFromPoint` 는 `pointer-events: none` 인 요소를 건너뛰는데 메시지 창이 바로 그렇다(`_rm2000.css`) — 그래서 창 안의 글자를 찍으면 뒷배경이 잡혀 오판한다. `occludedRatio` 는 기록만 하고 게이트로 쓰지 않는다. 실제로 남아 있는 사례: 대상 선택 국면에서 선택된 적의 HUD 카드 제목이 상단 메시지 창 밑에 들어간다. 제대로 잡으려면 힙테스트가 아니라 픽셀 비교가 필요하다.
- 행 설명(`.battle-command-text small`)은 **한 토막**만 보인다: 스킬 행은 `MP n`(`skillMpDetail`), 아이템/뒤로 행은 비어 있다. 범위·위력·상태 부여 같은 전체 설명은 `commandButton(..., hint)` 로 `title`/`aria-label` 에만 실린다. `MP 8 · 적 1명 · 위력 30 · 화상 부여` 식 합성 문구를 행에 되돌리지 말 것. 계약: `test/e2e/_battle-menu-fixed.spec.ts` (패널/행 높이 동일, 메뉴 박스 붕괴 금지, 설명에 `·` 금지, 오버플로 스크롤 + 커서 추적).
### 스킨 CSS 캐스케이드와 저작 가능 스킨

- Battle CSS cascade contract (2026-08-27): `src/styles/runtime/index.css` imports 18 battle leaves into `layer(runtime)` in source order and carries **zero importance flags**; per-skin files in `src/styles/runtime/battle-skins/` load after it, so a skin rule scoped to `[data-battle-ui-style="classic"][data-battle-skin="<id>"]` already wins on specificity + source order. `_rm2000.css` is therefore **flag-free**, and `test/battleRm2000PixelGrid.test.ts` audits three invariants for it: no forced declarations, every px literal even, and at most four even font-size steps (26 / 20 / 16 / 12 px — the 640x480 logical stage is drawn at half-integer device scales, so odd logical px land on half device pixels). When a shared or other-skin rule must keep its forced declaration for the other 11 skins, narrow it away from rm2000 with a **specificity-neutral** `:not(:where([data-battle-skin="rm2000"]))` / `:not(:where([data-battle-skin="rm2003"] *))` instead of raising specificity — that is what the generic battler sizes in `_battlers.css` do (`.battle-skin-actor-image`, `.battle-enemy-image`), and it is why the other skins stayed byte-identical when the 279 rm2003(now rm2000) flags were deleted. The consolidated classic layout lives in `_rm2000.css` scoped to `[data-battle-ui-style="classic"][data-battle-skin="rm2003"]`. An absolutely-positioned grid child uses its **grid area** as containing block — the message window spans `grid-column/row: 1 / -1` so `top` anchors to the scene, not the HUD row. `--battle-stage-inset-top` is declared **exactly once** (`battle/01-scene-base.css`) as `var(--battle-stage-skin-inset-top, 48px)`; a skin retunes the stage only through that knob (`_rm2000.css` sets `48px`), so the battler groups (`battle/07-640-scene-turn-ribbon.css`), `.battle-animation-layer` and `.battle-effects-layer` always resolve to the same box and the percentage `--battle-node-x/y` anchors land on the same point. The shared "compact HUD layer" in the battle leaves owns the 320x240 stage geometry (scene grid `1fr + var(--battle-hud-height)` = 96px, HUD row placement, victory box sizing) **and the typography floor**: all battle text sits on the runtime pixel grid (9px primary / 7px secondary Galmuri11, never sub-7px) - the old 2.5-7px "cram-to-fit" pass was removed because it rendered as unreadable smudge at integer stage scale. The root command menu shows one-line entries (`small` detail hidden unless the menu has a `.battle-submenu-header`), and `.battle-command-panel` is pinned to `height:100%` of its `battle-command-host` grid cell so larger type compresses rows instead of overflowing the HUD.
- Battle UI skin is project-level presentation. **All 12 registered skins are authorable since 2026-09-25** — 11 are glass-skeleton variants (layout × HUD × palette) and one is `pokemon` (see "지원 전투 시스템은 둘뿐이다" above for the exact contract). `system.battleUiStyle` (default `rm2000` via `DEFAULT_BATTLE_SKIN_ID` — unset/unknown resolve to the default, legacy `classic` → `rm2000`, legacy `rm2003` → `rm2000`, `pokemon` → `pokemon`). DOM stamps `data-battle-ui-style` in `battleDom.ts`; CSS under `src/styles/runtime/index.css` plus per-skin overrides in `src/styles/runtime/battle-skins/` own layout. Do **not** author per-map-event skins. If a fight needs a different skin later, override at `battleProcessing` / troop (same layering as `battleFlow`), not on every event row. Keep rules in `src/battle`; skins stay presentation-only. Pokemon skin uses its own 1:1 staging (enemy upper-right / ally lower-left) and does not reuse classic left-right columns.
### Gen 1(포켓몬식) 규칙 모델

- Gen1 rule model is authored as `system.battleModel` (`rm2k3` default, or `gen1`) and stamped on `body[data-battle-model]`. It gates **rules only**, never presentation. Exact cartridge-oriented authorities live in `src/battle/gen1/{rng,damage,capture,status}.ts`; `runtime.ts` adapts the injected `[0,1)` session RNG to bytes and calls those modules. Strict flow orders switch → field command → move priority → paralysis-adjusted Speed, and consumes randomness only for a real tie. Do not confuse `SkillRecord.movePriority` with `EnemyActionPattern.priority` (AI weight). The rm2k3 path must remain unchanged.
- Gen1 runtime damage uses `resolveGen1DamagingMove`, not the legacy `applySkillLike` approximation. Physical/special class comes from `DatabaseElementRecord.kind`; the formula preserves nested floors, paired quarter-scaling above 255, critical-level substitution, burn on noncritical physical Attack only, authored state Attack/Defense multipliers, STAB then each defender-type floor, `217..255` damage bytes, and the nominal-100%-accuracy `255` miss. Gen1 has no defend-halving step. Player PP is consumed exactly once only after pre-action status permits the move; `{kind:"attack"}` is accepted as Struggle only when no usable move remains, then uses 50-power Normal and `max(1,floor(damage/2))` recoil. Auto battle and enemy fallback must choose a learned usable move before Struggle. Red/Blue non-link enemies have unlimited PP. `battlePredict.predictSkillDamage` and enemy AI use the same damage class and modifier order with deterministic prediction values.
- Gen1 capture runtime uses `attemptGen1Capture`: ball classes select the original Rand1 domain, status applies the byte offset, HP derives W/X, and Rand2 plus the original shake thresholds decide the result. Trainer battles are rejected before item consumption or RNG. Rejection sampling stays exact for advancing RNGs and has a bounded deterministic fallback for pathological constant injected RNGs. Successful snapshots clamp HP to the captured species maximum, preserve persistent major status/turns, four moves, and PP, and drop `removeOnBattleEnd` buffs. `captureSuccessRate(..., {model:"gen1"})` remains a compatibility/preview helper and is not the runtime verdict.
- Gen1 major status is authored through `StateRecord.gen1MajorStatus`. `applyGen1MajorStatus` permits only one poison/burn/sleep/freeze/paralysis state; post-hit chances use the cartridge `floor(percent*255/100)+1` boundary while 100% effects are unconditional after the move hits. Poison-type targets reject poison; damaging burn/freeze/paralysis side effects reject a target sharing the move type; Electric status moves reject Ground. Sleep lasts 1..7 turns and its wake turn loses the action. Freeze has no natural thaw, but a successful Fire move carrying a burn side effect clears freeze instead of applying burn (Fire Spin-like moves without that effect do not). Paralysis blocks 63/256 actions and quarters ordering Speed, and poison/burn deal `max(1,floor(MaxHP/16))` after the attempted action. The generic RM2K3 `runStateUpkeep` path is bypassed for Gen1. Pure golden contracts are `test/gen1DamageGolden.test.ts`, `test/gen1CaptureGolden.test.ts`, and `test/gen1StatusGolden.test.ts`; live wiring is pinned by `test/gen1RuntimeExactIntegration.test.ts`.
- Gen1 defaults to one active party monster when no option/troop/system `activeSlots` is authored; RM2K3 keeps its whole-party fallback. Cartridge type meaning does not require literal English ids: `typeChart.gen1CanonicalTypeForId` recognizes canonical ids, common prefixes such as `type_fire`, and the bundled Korean labels, while damage still indexes the author's actual chart ids.
- Gen1 presentation trim lives in `src/styles/runtime/battle/21-gen1-hud-type-badge.css`: the Pokemon skin hides MP text/bars and every ATB fragment (`display: none`) while leaving the DOM in place, because `setVitalNode`/`statBar` sync values through those nodes for all skins. Skill submenu buttons get a `.battle-command-tag` badge from `SkillRecord.elementId` (label resolved through `database.elements`, so the demo authors Korean type names and adds the missing `grass` record); typeless skills get no badge. `sendOutDirectorState` adds a second intro beat (`가라, X!`) when the lead ally carries `monsterInstanceId`, so a monster-party intro costs `2 x BATTLE_INTRO_MS` before the command prompt. Unit contract: `test/gen1IntroTypeBadge.test.ts`; browser evidence: `test/e2e/gen1-hud-trim.spec.ts`.
### 능력치 단계 −6~+6 (포켓몬식, 2026-10-16, poke-depth PR1)

- 데이터: `SkillRecord.statStageEffects?: {stat, stages(−6~+6, 0 제외), chance?, target?: "target"|"self"}[]`(최대 4). stat 은 `attack·defense·spAttack·spDefense·speed·accuracy·evasion` 일곱. 생략하면 필드 자체가 없다 — 기존 프로젝트는 저장 바이트 그대로(`normalizeSkillRecord` 화이트리스트가 값이 있을 때만 싣는다). 정본은 `src/battle/statStages.ts`.
- 런타임: `MutableBattler.statStages`(0 아닌 칸만, **저장하지 않는다**). 기술이 명중하면 `applyStatStageEffects`(runtime.ts)가 `shiftStatStage` 로 옮기고(±6 에서 멈춤) `special` 타임라인 엔트리에 `statStage:{stat,before,after,requested}` 를 싣는다. 피해 기술은 피해가 0 보다 클 때만, 대상이 이미 쓰러졌으면 건너뛴다. `chance<100` 은 gen1 이면 `gen1EffectChanceSucceeds`(카트리지 경계), 그 밖은 `rng`. 100% 는 굴리지 않는다(바이트를 안 쓰므로 단계 기술이 없는 게임의 난수열은 그대로). 자기 대상 단계 기술은 gen1 명중 바이트도 쓰지 않는다. **교체해서 빠지거나 나오면 초기화**(`switchActiveActor`), 전투가 끝나면 배틀러가 사라지므로 이월 없음.
- 배율은 gen1/damage.ts 의 카트리지 표(25%~400%, `applyStatStageRatio`)를 공유: gen1 은 `modified` 쪽에만 곱한다 — **급소는 단계를 무시**(`unmodified` 사용)하는 원작 규칙이 그대로다. 물리=공격/방어, 특수(마법 속성 기술·`statistic:"mind"`)=spAttack/spDefense, 스피드는 행동 순서(`strictRoundActions`·`agilityMultiplierForStates`·gauge 충전), 명중률·회피율은 gen1 `scaledGen1Accuracy`(피해 기술·상태 기술 모두), 그 밖 모델은 `withAccuracyStages`. 상태(`state_attack_up` 같은 이진 배율)와 **곱으로 겹친다** — `battleStates.ts` 의 `attackMultiplierForStates` 등이 상태 배율을 clamp 한 뒤 단계 배율을 곱하므로 서로의 한계를 먹지 않는다. 예측(`battlePredict`·`predictSkillDamage`)도 같은 함수를 쓴다(스냅샷의 `statStages` 를 읽는다).
- 화면: `BattleBattlerSnapshot.statStages`. `battleFieldDom.statusIconCluster` 가 상태 알약 뒤에 `.battle-stage-pill(.battle-stage-pill-up|down)` — `ATK↑2`·`SPE↓1`(testid `battle-stage-<battlerId>-<stat>`, `data-stage-stat`/`data-stage`, aria-label 「공격 +2단계」)을 붙인다. 알약 묶음은 `data-has-stages`. CSS 는 `03-vxace-status-nodes.css` 끝(올림 파랑/내림 붉은 계열, 방향은 ↑↓ 글자로도 읽힌다). 에메랄드 HP 상자에서는 단계가 있을 때만 알약 묶음이 막대 줄(2행)에서 3행으로 내려와 「HP」 글자와 겹치지 않는다(`emeraldSurfaces.css`). 문장은 시퀀서 `statStageLine`(에메랄드면 「야생/상대」 접두 이름 + 「공격이 크게 올랐다!」·한계 「공격은 더 이상 오르지 않는다!」)과 대상 위 「공격↑」 팝업(`statStagePopup`). 알약도 아직 재생 안 한 변화는 `battleDom.pendingStageView` 가 되감아 문장과 같은 박자에 바뀐다(상태 배지의 `pendingStateView` 와 같은 장부). 기술 상세 줄·DB 스킬 요약은 `statStageEffectText`(「상대의 공격 −1단계 (20%)」).
- 조수 도구: `upsert_skill`(`dbTools.ts`)의 `statStageEffects`. 모르는 stat·0 단계·범위 밖·모르는 키는 허용 값을 담아 `ToolError`(`invalid-stat-stage-effects`), 빈 배열이 해제. 능력 색인 레시피 `monster-battle-depth`·몬스터 프롬프트(`monsterGameRequest.ts`)에 같은 안내.
- `build_monster_game` 의 공명울음·모래장막(`state_*_down`) 같은 하락과 「결의의발·순풍깃·암석갑옷」 상승은 이진 상태 대신 단계(−1/+2)로 건다(`roster.ts` `STAGE_DEBUFF`). 상태이상(독·화상·수면·마비·얼음)은 그대로 상태.
- 검증: `bun scripts/qa/poke-depth/stages.probe.mts`(엔진 수치), `scripts/qa/runtime/poke-depth-stages.capture.mjs`(출하 플레이어 화면). 단위 계약 `test/statStages.test.ts`.
- 남은 것: 아이템으로 거는 단계(X공격 등)·교체 시 「깨우기」 같은 단계 초기화 기술(하얀안개)·급소 때 상대 방어 단계 무시 외의 세부(화상 반감 순서)는 다루지 않는다. 특수공격/특수방어를 분리한 종족값은 없다(몬스터 `mind` 하나가 둘 다) — 단계만 둘로 나뉜다.

### 플레이 모드 런타임 (이 절에 섞여 있는 비전투 항목)

- Play-mode map depth (`src/player/characterDepth.ts`, `playSceneMapRuntime.ts`): characters use `PRIORITY_DEPTH_BASE + worldY` (`same` = 200k). **★ upper tiles** (passable overlays / tree canopy) stay on `upperTileLayer` at 250k. **× solid upper tiles** (furniture) share same-priority y-sort with the player so standing in front of a desk draws above it; tracked on root and destroyed on re-render. Tests: `test/characterDepthYSort.test.ts`.
- **Airborne characters (jump / dropIn) lift the sprite origin, never `sprite.y`** (`src/player/characterHop.ts`). `originY = 1 + liftPx / (height × scaleY)` renders the sprite higher while the ground line stays put, because `sprite.y` is the input to `characterDepth` (TILE_SIZE=16 means 16px of `y` is exactly one depth row), to `startFollow(player)` camera tracking, to `spriteToTilePosition` light-source tiles, to five `Math.floor(sprite.y / 16)` tile probes, and to action-combat knockback tweens. **Call-order contract:** Phaser `setFrame` calls `updateDisplayOrigin()` and wipes the lift, so `applyHopFrame` must run *after* the frame update. `characterHopRuntime.ts` is the single glue both the player (`playSceneMovement.ts`) and NPCs (`playSceneAutonomous.ts`) use: `applyHopFrame` per frame, `finishHop` on the landing frame, `abortHop` on interrupts (map reset, `stopCommandMovement`, sprite destroyed). Airborne-only ground shadow (`characterShadow.ts`) is a runtime canvas ellipse on the root display list at depth `50_000 + groundY` (the empty band under `below` characters). **Draw the ellipse into a detached canvas first and hand the finished canvas to `textures.addCanvas`** — the `textures.createCanvas` + draw-later + `refresh()` shape renders nothing here (measured 2026-08-29: the image had `visible=true`, correct alpha, depth inside the band and sat inside the camera, yet no pixels reached the frame; the same `add.image` with an already-loaded texture key rendered fine, so the GL texture from the empty canvas was never updated). landing impact (`characterLanding.ts`) is a pure plan (shake ms/ratio scaled by height, dust, SE) plus a sink, and `prefers-reduced-motion: reduce` drops shake and dust but keeps the SE. `__oprnCharacterSprites` reports `liftPx` per sprite (the inverse of the origin formula) since the lift is invisible in x/y. Tests: `test/characterHop.test.ts`, `test/runtimeCharacterHop.test.ts`, `test/runtimePlayerHop.test.ts`. Knockback (`applyKnockback`) tweens an event sprite's `x`/`y` while `updateActiveNpcMove` also writes position every tick, so a knocked-back mover finishes at its original route target and only re-syncs on its next step — that desync predates hops and applies to walking movers identically. The lift itself is safe: `finishHop` always runs at the end of the flight, so a knockback mid-air cannot leave a character stuck in the air.
- Editor URL project deep-link: `?project=<legacyDb-project-id>&name=<title>` (`src/project/projectUrl.ts`). `project` wins over localStorage/env project id on load; successful remote load/reconnect/reload rewrites the bar with id + `meta.title`. Legacy `?projectId=` is still read.
- Play boot diagnostics (`src/player/playBootDiagnostics.ts`): each test-play/new-game boot stage (`engine`/`map`/`ready`/`refresh`/`error`/`timeout`) is recorded best-effort to the existing AI activity path — local ring buffer, LegacyDb `ai_activity_logs` (or `ai_analysis_runs` fallback), and DEV disk mirror. Console: `[play-boot] …`. Browser: `window.__rpgzzuPlayBootLog()`. Loading overlay is removed as soon as `PlayScene.create` reports ready so a heavy `refreshRuntimeSurfaces` cannot leave the UI stuck on “준비 완료”.

- `PlayScene` is the play-mode scene entry point. It wires map loading, player input, runtime overlays, battle entry, and scene-level helpers, but it should not own game rules.
- Play-mode map rendering shares default Combined Town terrain quarter composition with editor previews through `src/project/defaults/terrainQuarterAutotile.ts`; `terrainQuarterSources()` returning `null` means the saved tile should be drawn as one raw tile.
- Play mode uses a 320x240 logical play stage scaled by the largest integer that fits entirely inside the available viewport. The viewport stays black for letterboxing, the scaled stage stays centered, and stage-mounted DOM overlays should respect the crop-safe CSS variables from `playSurface.ts`; those crop values are normally zero except for sub-320x240 degenerate viewports.
- Zone feedback is scene-local presentation owned by `src/player/zoneFeedback.ts` and `src/player/playSceneZoneFeedback.ts`. It consumes only UI entries appended after the active scene/session cursor, so saved `m2Runtime.ui` history never replays after load or remount; late creation of the runtime UI array still consumes its first new entry. Banners, checkpoint toasts, incomplete objective chips, and a facing action prompt mount on the dialogue host and are suppressed by dialogue, battle, title, game-over, main/status menu, shop, inn, chest, and ending overlays. `feedbackSuppressedByOverlay` runs every play frame with one combined selector: the dialogue host once (a detached host still counts), then that host's document once. Unchanged lines keep their text nodes, and a frame with no new or expired message reuses the feedback model. The standalone/editor CSS closure is `src/styles/runtime/playerRuntime.css` -> `zoneFeedback.css`; do not import the module a second time from an entrypoint.
- The play status menu is a stage-mounted, map-preserving edge-dock UI owned by `src/player/playerStatusMenuController.ts`, `src/player/playerStatusMenuDetails.ts`, and the final `src/styles/runtime/statusMenuEdgeDock.css` cascade. The primary dock remains exactly six entries (items, skills, equipment, party, record, system) and since 2026-09-03 it is a **left-anchored vertical rail** (`--status-rail-*` / `--status-area-*` tokens at the top of `statusMenuEdgeDock.css`): rail left 7px width 56px, party glance folds to a 2×2 grid top-right of the rail, the full detail panel fills the right area below the party, and party/record/system disclose their nested commands in a **vertical fly-out tray** (width 104px) anchored bottom-left of the right area beside the rail. 예전 배치(하단 가로 독 bottom 16 h46 + 상단 4열 파티)로 되돌리지 말 것 — 아이템·상세 창이 두 띠 사이에 끼었다. 기하 회귀는 `node scripts/qa/runtime/status-menu-layout.probe.mjs` (레일 세로·비겹침·잔림 판정 + 스샷 5장, `verify-shots/runtime-qa/status-menu-layout/`). Full work panels appear only after a concrete command is selected. **작업 패널은 쇼케이스를 갖는다 (2026-09-03):** `renderStatusMenuDetailPanel({ showcase: true })` 가 커서가 올라간 항목의 그림(아이콘 28px / 얼굴 32px)·이름·수치·설명 전문을 목록 오른쪽 86px 칸(`status-menu-detail-showcase`, 패널 `has-showcase`)에 그린다. 트레이·확인 카드는 `showcase:false`. 설명을 행 안에 다시 넣지 않는 계약(행 높이 2배 사고)은 그대로다 — 쇼케이스는 목록 바깥이다. 목록 행 아이콘은 10→14px, 행 22px, 스냅 단계 `--oprn-menu-row-step: 24px`(행+간격, 실측값 — 놓치면 마지막 행이 잘린다). 파티 얼굴 22→30px. 본문 글자는 8→7px(설명 6.5px) — 스테이지 3~4배 확대에서 8px 가 크다는 피드백. 회귀: `test/playerStatusMenuEdgeDock.test.ts`(쇼케이스 DOM), 프로브(쇼케이스 그림·설명 미잘림·행 정수배·7px). 파티 카드·상세 패널·명령 독은 **저작 윈도스킨을 그리지 않는다** (2026-08-30, PR #301). `--runtime-window-*` 토큰이 `src/styles/runtime/system.css` 의 `--runtime-glass-*` 를 가리키게 재정의되어, 런타임 인터페이스 전체가 rm2003 전투 HUD 의 글래스 크롬 하나로 통일된다. 즉 **데이터베이스 → 시스템에서 고른 윈도스킨은 전투 창 5개에만 적용된다** — 필드·메뉴·상점·타이틀은 글래스 고정이며 이것이 의도된 제품 결정이다(사용자 확인 완료). 배관과 프로젝트 데이터는 그대로 살아 있어 `--runtime-window-skin` 은 여전히 심어지고(`test/runtimePlayWindowSkins.test.ts:224-232` 가 고정), `_windowskin.css` 의 전투 5창 계약도 그대로다(`:95-110`). 메뉴는 여전히 불투명 전체 화면 창이 아니라 무대에 마운트된 맵 보존 엣지 독이다. Returning to title is destructive: the system tray exposes a visible warning and the controller requires a second confirmation in a compact confirmation card before leaving play. The primary dock or active detail list keeps real DOM focus after every render and exposes its selected child through `aria-activedescendant`; keep that state synchronized with roving child `tabIndex` and `aria-current`. Its keyboard cancel stack is one level at a time: item target or equipment candidate list -> slot/actor list -> group context tray or command rail -> close. Detail cursors are preserved per submenu key, and invalid Enter on empty/disabled detail lists should emit the menu invalid feedback without changing state.
- **ESC 메뉴 모션은 켜고 끌 때만 (2026-09-01).** `.oprn-status-menu` 에 `juice-menu-open` / `juice-menu-close` 만 움직임을 준다. 커서·결정·뒤로·거절은 소리와 클래스만 남기고 오버레이 `filter`/`transform`/`outline` 을 걸지 않는다 — 부모가 움직이면 `backdrop-filter` 가 맵을 같이 흔든다. 상점 행 거절 흔들림(`.juice-menu-invalid` 가 행에 붙음)은 그대로다. 선택 표시는 독 `.selected` 배경·밑줄과 상세 행 inset 막대만 쓴다. 커서 이동 때 오버레이 루트를 제거하지 않는다(`adoptStatusMenuPanel`) — 통째로 갈아끼우면 맵이 한 프레임 드러난다. 회귀: `test/runtimeJuiceSelectCss.test.ts`, `test/playerStatusMenuClosingGuard.test.ts`.
- **아이템 탭은 소지 장비도 보여 준다 (2026-09-01).** 예전 목록은 `database.items` 인벤토리만 그려서 장착 중인 검·갑옷이 안 보였다. 목록 맨 위 `장착 중` 행(`status-menu-owned-equipment-worn`)은 보기 전용이라 첫 결정 칸은 회복약 같은 아이템에 남긴다. 가방에만 있는 장비는 `N개` 행으로 아이템 아래에 붙이고 Enter 는 그 부위 장비 화면으로 간다. `status-menu-item-*` 접두와 분리해 아이템 행 수 단정을 깨지 않는다. 회귀: `test/playerStatusMenu.test.ts`.
- **Monster field medicine (2026-10-03):** when `battleParty:"monsters"` (or its legacy flag) is enabled, ordinary `medicine` with ally/allAllies scope targets live party instances in the native item target menu. `project/monsterMedicine.ts` shares read-only eligibility previews and HP/status/PP mutation; actor/class-restricted medicine remains ineligible for monsters. Cures clear persistent `stateTurns`, ordinary medicine rejects fainted targets, and an ineffective use consumes nothing. `allAllies` applies to eligible party monsters and commits one inventory use. Care-profile items retain their separate care path. Optional `ppRecovery` restores each known move's capped PP in field and battle; MP recovery remains independent. PP-only medicine is included in battle commands and uses a special timeline message, so PP gains never count as HP/MP healing.
- Player save slots are runtime-session snapshots in `src/player/saveSlots.ts`. Optional slot metadata such as `mapName`, `partyLevel`, and `playTimeSeconds` is non-breaking and must remain load-compatible with older snapshots that omit those fields.
- **상태 메뉴 시계는 세션 플레이 시간을 읽는다 (2026-10-23).** `status-menu-time` 의 값은 `session.playTimeSeconds`(세이브에 실려 오고 필드 틱이 늘리는 정본)이고 `createPlayerStatusMenuSnapshot` 이 `formatPlayClock`(h:mm)으로 그린다. 예전에는 부팅 시각 기준 벽시계(`performance.now() - playStartedAt`)를 썼기 때문에 **불러온 판이 언제나 0:00 부근**이었고, 메뉴가 열려 있으면 틱이 멈춰 시간이 서 있었다. `playStartedAt`/`getPlayStartedAt`/`elapsedMs` 배관은 제거됐다 — 다시 벽시계로 돌리지 말 것. 회귀: `rt-fallen-star-status-clock-after-load`(실기), `test/playerStatusMenu.test.ts`.
- **타이틀에 새로 들어올 때 커서는 첫 항목(새 게임) (2026-10-23).** `renderTitle` 은 `emitEnterJuice !== false`(새 진입)일 때 `titleMenuIndex` 를 0 으로 되돌린다. 예전에는 「이어하기」로 내려 둔 커서가 페이지에 남아, 게임 오버 → 타이틀 → Enter 가 **새 게임이 아니라 이어하기**를 눌러 죽은 판의 오토세이브로 돌아갔다. 방향키 이동은 `updateTitleSelection` 만 쓰고 `renderTitle` 을 다시 부르지 않으므로 이동 중 선택은 유지된다. 회귀: `rt-new-game-after-title-return`(실기), `test/playerRunControls.test.ts`.
- Exported web players set the save-slot localStorage namespace to `oprn-export:<projectId>` before showing the title screen (saves left under the pre-2026-09 `rpgzzu-export:` namespace are copied to the new one on the first boot, old keys kept), so standalone builds do not collide with editor/dev save slots. Keep `setSaveSlotStorageNamespace()` in `src/player/saveSlots.ts` compatible with the existing default `oprn:save-slot:*` keys.
- Session checkpoints live in `src/player/checkpoints.ts` as a single WeakMap-backed slot per active `PlaySession`. `checkpointSave` stores a save-slot-style snapshot for retry, but checkpoints are intentionally not serialized into save files or project JSON; normal save/load starts without a checkpoint.
- Game over is now a retry loop when a checkpoint exists: `killPlayer` zeros the party, marks death state, and opens the game-over overlay with `다시 시도` plus `타이틀로`; without a checkpoint only title return is available. Keep keyboard behavior on the same terminal cursor/menu conventions as existing overlays.
- **패배 결말은 호스트 한 곳에서만 결정한다 (2026-08-28 실측 수정).** `canLose=false` 전투의 `defeat` 는 게임 오버다: `src/player/playSceneDefeat.ts` 의 `applyBattleDefeat` 가 파티 HP 를 0 으로 만들고 `state_death` 를 붙인 뒤 게임 오버 오버레이를 띄우며, **이벤트 전투·랜덤 인카운터·필드 스폰 접촉이 모두 이 한 경로를 쓴다.** 이전에는 필드 스폰만 처리했고 (1) 이벤트 `battleProcessing`(`playSceneInterpreter.ts`)은 결과를 `session.battleResult` 에만 적고 이벤트를 계속 실행했으며, (2) 랜덤 인카운터(`playSceneMovement.ts`)는 `void scene.playBattle(...)` 로 결과를 통째로 버렸다. `battleRewardsToSession` 이 `canLose=false` 패배의 write-back 을 건너뛰므로 파티는 전투 전 HP 로 멀쩡히 걸어나갔다 — 즉 **패배해도 아무 일도 일어나지 않았다**. 헤드리스 하네스(`sceneTestRunner.ts`, `walkthroughRunner.ts`)는 처음부터 `defeat + !canLose` 를 파티 사망/게임 오버로 모델링하고 있었으므로 출하물이 자기 하네스와 어긋난 상태였다. `canLose=false` 패배는 이벤트를 그 자리에서 종료한다(`{ kind: "done" }`) — 전멸한 파티로 뒷 커맨드가 이어지면 게임 오버의 `다시 시도`(`restoreCheckpoint`)와 살아 있는 인터프리터가 충돌한다. `canLose=true` 패배는 기존대로 게임 오버 없이 필드로 복귀하고 `defeatBranch` 를 실행한다. 랜덤 인카운터도 결과를 `session.battleResult` 에 적는다(페이지 조건·`fork(battleResult=...)` 의 SSOT). 회귀: `test/battleDefeatOutcome.test.ts`, 실기 증거: `npm run qa:runtime -- --scenario battle-defeat`.
### 전투 흐름 · 몬스터 수집 · 트룹 이벤트 · 보상

- The interpreter is the command / tool executor for in-play events. Keep command / tool resolution, branching, pauses, and step results in the interpreter layer; let `PlayScene` only consume those results.
- Battle runtime lives under `src/battle` and should stay self-contained. `PlayScene` can launch battles and render the battle UI, but battle state, turn flow, damage, rewards, and result resolution belong in battle runtime.
- Troop enemy placement is authored once as canonical side-view coords (`TroopMemberRecord.x/y`, left anchor x≈84 — `classicEnemyFormation` in `src/battle/battlerPlacements.ts`) and resolved per skin by `resolveSkinEnemyPositions` (same module) — the single function the battle DOM and the DB troop preview both call over **authored** x/y. `MutableBattler`/`BattleBattlerSnapshot` carry `authoredX/authoredY` alongside the legacy SC12 `battleX/battleY`. `autoAlign=true` returns `BATTLER_PLACEMENTS[skin].enemy(i,n)` unchanged (feet-ratio fixture stays locked); manual side-view/active recenters x>150 into the classic left formation (same rule as legacy SC12, now skin-aware); manual frontal/first-person shifts the whole row uniformly from the troop mean-x deviation (damped 0.5, nameplate spacing preserved). DB preview renders skin `party()` seats in the same 0..160 space and warns when authored x diverges from the rendered seat. Contract: `test/troopSkinPlacement.test.ts`.
- Battle flow is authored as `system.battleFlow` with optional `troop.battleFlow` and battle-start/runtime option override; when none is set the runtime falls back to `"strict"` (was `"gauge"` before the 2026-08 default flip). `"gauge"` preserves the semi-active charge flow; `"strict"` starts a round by collecting one command / tool from each acting party member, chooses enemy AI, then resolves actions by agility with actor-side ties before enemy-side ties and side-local index order. Strict flow has a round cap (`STRICT_MAX_ROUNDS = 200`): if neither side can end the battle (e.g. all actors permanently incapacitated and enemy cannot kill), the battle resolves as a stalemate escape instead of recursing without bound. Strict flow does NOT support `wait` pause (synchronous — `pendingWaitMs` is never consumed) or `m2-108 actionTimes` extra actions (round-based — extra actions cannot be granted mid-round); both log `unsupported` when authored in strict.
- `turn`·방어·커맨드 적법성의 의미는 두 플로우에서 통일됐다(2026-09-12, 11판 실플레이 적대 리뷰 후속). `turn` = **완료된 행동 사이클 수**: strict 는 라운드 완료 시 +1, gauge 는 생존 배틀러 전원이 행동(또는 행동 불가 스킵) 슬롯을 한 번씩 소비할 때 +1(`gaugeCycleActed`/`markGaugeActionCycle` — 사망한 배틀러는 대기 목록에서 빠진다). 예전에는 gauge 가 적 행동 1회마다 +1 이라 `turn`/`everyRound` 트룹 조건과 적 행동 패턴의 `turn` 조건이 모델마다 다른 케이던스로 발화했다. 방어(`defending`)는 **다음 자기 행동까지** — gauge 에서는 `applyActorCommandEffect`·`executeEquipmentUse` 진입 시 해제되고, strict 의 라운드 유지와 같은 가치를 갖는다(예전 gauge 는 적 1회 행동마다 전원 해제 — 적 3체 기준 1/3 성능이었다). 커맨드 적법성은 `actorCommandLegality` 하나가 `beginActorCommand`(대상 선택 전)와 `isValidActorCommand`(실행 시) 양쪽을 가린다 — gen1 에서 사용 가능한 기술이 남은 액터의 통상 공격은 대상 선택을 열지 않고, 커맨드 카드에서는 inert+사유(`battleCommandDom.commandControl`)로 그려진다. `predictSkillDamage` 의 rm2k3 분기는 런타임과 같은 상태 배율·`MIN_DAMAGE_RATIO` 하한·방어 자세 반감 순서를 쓰고, 4행 스크롤 커맨드 카드에는 넘침이 있으면 `▾` 큐(`.battle-command-scroll-cue`)가 뜬다. 회귀 계약: `test/battleAdversarialFixes.test.ts` 후반 describe + `test/battleDomKeyboard.test.ts` 말미.
- Active battle slots are authored as optional `system.activeSlots` or `troop.activeSlots`, with runtime option override. When omitted, the whole party remains active for legacy behavior. When set, only the first N party members are active; reserves stay in `BattleSnapshot.reserveActors` and are not serialized into save/project runtime state beyond normal session party/vitals. In monster-party battles, `participatingActorIds` is the reward authority: reserve snapshots do not receive monster EXP or appear in monster level-up previews until they actually enter battle. Regular actor-party battles retain the legacy rule that the live companion-monster party receives EXP and previews as a whole.
- Actor command / tool kind `"switch"` swaps an active actor with a living reserve. Strict flow resolves switch actions before speed ordering in the same round; gauge flow applies the switch immediately and resets outgoing/incoming gauges. If an active actor is defeated while a living reserve exists, the next command / tool phase exposes `forcedSwitchActorId` and accepts only a valid switch before normal battle flow resumes.
- Class battle commands are runtime data. `classes[].battleCommands` is consumed by the battle DOM in authored order, with fallback to attack/skill/item/defend/escape only when a class has no usable runtime command. `skillSubsetName` filters the skill submenu by `SkillRecord.type`, `skillId` invokes a specific skill, and `guard` is a supported alias for the existing `defend` action.
- Class battle commands use `"switch"` for 교체; legacy `"event"` is still accepted as a compatibility alias but should not be authored for new data.
- Monster collection is gated by `system.monsterCollection`. When enabled, runtime actor commands may expose `"capture"` and class command / tool rows can author it; when omitted or false, default battle command / tool UI does not add capture.
- Monster species are authored in optional `database.monsterSpecies[]` records with species id, name, monster graphic, optional `types` (max two), base stats, optional EXP curve, capture rate, level skill list, and optional `evolutions`. Battle `EnemyRecord.speciesId` links an enemy battler to a collectable species without making enemy records become player-owned monsters. In a monster-party game, an enemy with no damaging action gets that species' moves learned by its level (`upsert_enemy` writes them; `enemyBattlers` fills an empty list at battle time) so the fight and a later capture use the learnset instead of Struggle with no moves. Troop `uncapturable:true` blocks capture attempts for bosses or scripted fights.
- Monster evolution records use `{ toSpeciesId, requires }`, where requirements can include `level`, consumable `itemId`, and `friendshipAtLeast`. Victory reward application grants EXP to the live monster party and runs deterministic level-up evolution checks after EXP/skill updates. `evolveMonster { instanceId, toSpeciesId? }` is the explicit event-command / tool path for item/scripted evolution; it keeps nickname, level, EXP, friendship, caughtAt, and instance id, recalculates HP from the old current-HP ratio, swaps species id, and merges newly available target-species level skills.
- `system.typeChart` is an optional authored Pokemon-style type matrix with `{ types, multipliers }`. When absent, battle damage stays legacy-neutral. When present, `SkillRecord.elementId` doubles as the attack type: damage multiplies attack type versus each defender species type, then applies 1.5 STAB when the attacking enemy species has the same type. Actor/enemy battles without linked monster species or typed skills remain unaffected.
- Capture uses battle RNG and item `captureProfile.multiplier` with `captureRate * (1 - currentHp / maxHp * 0.7) * multiplier`, clamped to 0..1. A valid failed attempt consumes the capture item and the actor turn; success hides/removes the target, records a captured monster snapshot, and excludes that enemy from EXP rewards.
- New monsters created by `giveMonster` without explicit EXP start at `totalExpForLevel(species.expCurve ?? DEFAULT_MONSTER_EXP_CURVE, clampedLevel)`. EXP is cumulative, so starting a high-level capture at zero incorrectly delays its next level. Explicit EXP (including zero) is preserved; existing instances and saves are not migrated. Regression contract: `test/monsterInitialExperience.test.ts`.
- `PlayScene` bridges successful battle captures into the live session through `giveMonster`, using the current map/tile as `caughtAt`. Headless `simulate_battle` accepts strict-script `"capture"` actions with `captureItemId` and returns first-sample `capturedMonsters` plus `capturedCount`.
- Runtime class changes live on `PlaySession.classOverrides`, not on `ActorRecord.classId`. `Change Actor Class` and `promoteActor` preserve level, clamp current HP/MP to the new class maximums, keep existing session-learned skills, immediately add class skills up to the current level, and save/load the override. Status menu, equipment permission checks, battle actor construction, level-up growth, learned skills, and class battle commands should all resolve through the effective class helper rather than reading `actor.classId` directly.
- Class promotions are authored as `ClassRecord.promotions[]` with deterministic requirements: `level`, `switchId`, `itemId` consumed on success, and `variableId` plus `atLeast`. `promoteActor { actorId, toClassId? }` selects the first satisfied promotion when `toClassId` is omitted and runs success/failure branches without pausing the interpreter.
- Strict battle snapshots include `roundLogs` for headless replay and tool assertions. `roundLogs[].participatingActorIds` and top-level `participatingActorIds` record actors that were active at least once, including actors switched in mid-round, so later reward policies can distribute from data without changing current reward payout behavior. Gauge UI elements should be hidden for strict snapshots rather than predicted from CSS.
- Troop battle events execute in `src/battle/battleEvents.ts`. Battle pages support message logs, choices (auto-following the first branch in headless runtime), common event calls, switch/variable/item changes, actor HP/MP changes, recover-all, `changeGold`, `changeExp` (party or single actor; amount may be `VariableOperand`), `changeLevel`, `learnSkill` (`action` learn/forget; empty/`party`/`all` actorId = whole party), `changeParty`, and the full M2 battle command set through `src/battle/battleM2CommandExecutor.ts`. `m2-098` 적 HP 변경, `m2-099` 적 MP 변경, `m2-100` 적 상태 변경, `m2-101` Enemy Encounter, `m2-102` Change Battleback, `m2-103` Show Animation(런타임 lastAnimation 세팅), `m2-104` Battle Events(같은 트룹 페이지 재귀 호출), `m2-105` Abort Battle(전투 즉시 중단 → escape 결과), `m2-106` Call Common Event, `m2-107` Force Escape, `m2-108` Action Times+ 가 전부 런타임에 구현되어 `editorOnly`/`unsupported`가 아닙니다. `wait` 명령은 런타임 `pendingWaitMs`를 적립해 tick이 일시정지하며, 한 tick이 wait 시간을 전부 소진하면 남은 deltaMs로 게이지 충전을 이어갑니다(전투가 잠깐 쉬는 연출). `playAudio`/`stopAudio`는 `BattleRuntimeOptions.playAudio`/`stopAudio` 콜백으로 호스트(`playSceneBattle.ts`)에 위임해 실제 오디오 엔진을 구동합니다. 호스트는 필드 인터프리터와 같은 규칙을 씁니다(#2586): 명령 전체(채널·볼륨·페이드인)를 `playAudioCommand` 에 넘기고 `setAudioState` 로 **그 채널**만 기록하며, 채널을 고른 정지는 `stopAudioChannel` + `clearAudioState(session, channel)` 로 그 채널만, 채널 없는 정지만 `stopAudioCommand`(전체)입니다. 예전에는 옵션을 버리고 모든 재생을 `session.audio.bgm` 에 썼고, `stopAudio("bgs")` 가 전 채널을 멈췄습니다. `inputWait`만 여전히 acknowledged 로그만 남깁니다(전투 중 입력 대기는 UI 연동 과제). Tier-1 커맨드(2026-08-20 Step 3)도 실제 실행됩니다: `label`/`gotoLabel`/`loop`/`breakLoop` 는 pc 기반 프레임 머신으로 페이지(호출 본문) 로컬 실행 — 라벨 탐색은 맵 gotoLabel(`src/player/interpreter/stack.ts`)과 동형의 활성 프레임 스택 탐색이라 fork 분기 안에서 상위 라벨로 점프는 되지만 미진입 분기 안의 라벨은 unsupported 로그(missing label), 루프 반복 상한은 루프 본문마다 10,000회다(맵 인터프리터와 같이 앞 루프·안쪽 루프가 다음 루프의 예산을 깎지 않는다). 라벨 점프 상한은 호출 하나당 10,000회다(동기 실행이라 맵의 100,000보다 엄격). `setFlag`/`timer` 는 배틀 이벤트 state(flags/timers 스냅샷 사본)에 기록되고 전투 종료 시 `applyBattleRewardsToSession` 이 세션에 write-back(타이머 진행/정지는 맵 씬 `playSceneTimers` 소관 — 배틀은 남은 초만 관리). `showAnimation` 은 m2-103 과 같은 `showBattleAnimation` 콜백으로 lastAnimation 을 세팅합니다("player" 타깃 → 행동 중 액터의 배틀러 id). `gameOver`/`killPlayer` 는 `abortBattle` 과 대칭인 `endBattleAsDefeat` 콜백으로 defeat 결과에 매핑되며(killPlayer 는 액터 HP 0 포함), defeat 이후 게임오버 vs 패배 복귀는 canLose 의미론(`battleRewardsToSession`/호스트)이 결정합니다. `changeFace`/`displayTextSettings` 는 메시지 스트립 프레젠테이션 상태를 이벤트 로그 detail(message)로 남깁니다. Step 3d(2026-08-20): RM2K3 배틀 허용 커맨드 `changeEquipment`/`promoteActor` 도 실제 실행됩니다 — 맵과 같은 전이 권위자(`transitionActorEquipment`/`sessionClass.promoteActor`)를 배틀 이벤트 state 오버레이(`actorEquipment`/`classOverrides` 세션 스냅샷 사본)로 실행하고, 해당 액터 배틀러의 파생 스탯(공/방/정신/민첩·최대 HP/MP·chargeRate·equipmentEffects)을 `battleBattlers.refreshActorBattlerDerivedStats` 로 재계산합니다. 스탯 산식은 배틀러 생성 로직과 단일 함수(`actorDerivedStats`)를 공유하며, 현재 HP/MP·게이지·상태이상은 보존(새 최대치 클램프만)합니다. 전직은 클래스 스킬 즉시 학습·승급 요구 아이템 소모·success/failure 분기(fork 와 같은 활성 프레임)·`flags.promoteActorSuccess` 까지 맵 의미와 동일하고, 배틀 커맨드 메뉴는 갱신된 `snapshot.classId` 로 새 클래스에서 해석됩니다. 전투 종료 시 `applyBattleRewardsToSession` 이 세션 `actorEquipment`/`classOverrides` 로 write-back 하며(전직 write-back 은 바이탈보다 먼저 `changeActorClass` 로 세션 최대치를 갱신), canLose=false 패배는 미반영(기존 의미론). 조건 평가는 `Condition` 유니온 전체(`battleResult`/`all`/`any`/`not` 포함)를 커버합니다. Unsupported battle-event commands must produce runtime `unsupported` logs and editor/lint partial-support badges instead of being silently ignored. Gold/party/skill/exp/level mutations live on the battle event state snapshot and are written back through `applyBattleRewardsToSessio…
- Change Battle Commands (`m2-092`) writes `session.actorBattleCommands[actorId]` (add/remove/set). Battle UI resolves menus through `battleCommandsForActor(..., { overrideCommandIds })`. Overrides persist in save slots.
- **RM2003 배우별 명령·공통 이벤트 명령·이도류 (2026-10-02):**
  - 메뉴 우선순위는 전투 중 이벤트로 바꾼 명령(`overrideCommandIds`) > 배우 고유 목록(`ActorRecord.battleCommandIds`) > 직업 `battleCommands`. 배우 목록은 전역 `database.battleCommands` 또는 그 배우 직업 명령에 있는 id 만 남긴다. 지운 명령이 `kind:"attack"` 으로 둔갑하던 override 경로의 함정을 배우 목록에는 들이지 않았다. 정규화는 빈 값과 중복을 걷고 7개까지만 두며, 비면 필드를 뺀다(`normalizeActorRecord`). 편집기의 액터 「전투 명령」 패널은 켜는 순간 직업 명령을 그대로 옮겨 온다. `databaseActions.updateDatabaseRecord("actors")` 는 필드를 하나씩 복사하므로 새 배우 필드는 거기에도 배선해야 저장된다.
  - `kind:"commonEvent"` + `commonEventId` 는 공통 이벤트를 부르는 전투 명령이다. 구형 `kind:"event"` 는 **교체의 별칭**이라 재사용하지 않았다. 고르면 `battleEvents.queueCommonEvent` 가 쌓고, 그 행동 뒤 `applyTroopEvents` 머리에서 합성 페이지 `command-common-event:<id>` 로 트룹 이벤트보다 먼저 돈다. 그래서 문장·선택지·기다림이 트룹 이벤트와 같은 정지·재개를 탄다. 공통 이벤트가 없으면 `resolveClassBattleCommand` 가 메뉴에서 빼고, `actorCommandLegality` 가 실행을 거부한다. 계약은 `test/rm2003BattleCommands.test.ts` 다.
  - 이도류: `EquipmentRuntimeEffects.attackHits` 는 든 무기마다 한 번, 「2회 공격」 무기는 두 번이다. 든 무기는 무기 칸과 `dualWield` 로 방패 칸에 든 한손 무기다. 두손 무기가 방패 칸에 겹쳐 적힌 것은 한 자루로 센다. 무기 아닌 장비의 `doubleAttack` 은 합을 최소 2로 올린다. 무기를 둘 이상 들면 `EquipmentRuntimeEffects.attackSwings` 가 타격마다 그 무기를 정한다. 한 타격은 그 무기의 공격력 보정과 공격 속성만 쓴다. `attackOffset` 은 다른 무기 공격력 보정 합의 음수다. 합산 공격력으로 두 번 치면 한 자루가 두 번 계산되어 이도류가 두 배로 세지기 때문이다. 계약은 「검+단검 = 검 한 번 + 단검 한 번」이다(`test/rm2003BattleCommands.test.ts`). 명중·치명·상태 부여는 장비 합산을 그대로 쓴다. `applyActorAttack` 은 `attackSwings` 가 있으면 그것을 먼저 쓰고, 없으면 `attackHits`, 그다음 예전 `doubleAttack` 규칙을 쓴다.
  - 「전투 명령 변경」(m2-092)의 더하기·빼기는 지금 메뉴(`baseBattleCommandIds`: 배우 고유 목록 > 직업 명령) 위에서 한다. 예전에는 빈 목록에서 시작해서, 아직 바꾼 적 없는 배우에게 「더하기」를 한 번 하면 메뉴가 그 명령 하나만 남았다(공격·스킬이 사라졌다). 같은 이유로 처음 「빼기」는 아무 일도 하지 않았다. 편집기 선택지에는 전역 `database.battleCommands`(공통 이벤트 명령 등)도 뜬다. 이 명령은 필드 전용이다(트룹 이벤트에서는 돌지 않는다).
  - 직업 전용 명령은 저작 시 자료집에서 확인하고 플레이에서는 그 배우의 현재 직업을 기준으로 적용한다. 전직으로 이전 직업의 오버라이드 명령이 빠지면 남아 있는 유효한 명령을 우선한다. 이전 직업 명령만 있었다면 현재 직업의 메뉴로 돌아간다. 마지막 명령을 직접 빼서 오버라이드가 빈 배열이면 배우·직업 메뉴를 복원하지 않는다. 장비가 준 기술 메뉴에서는 각 기술의 사용 가능 여부를 확인하고, 고를 수 있는 행동이 없으면 「대기」로 방어 효과 없이 차례를 쓴다.
- Side-view battler presentation uses `BattleBattlerSnapshot.pose` (`idle`/`attack`/`hit`/`defend`/`dead`) from `src/battle/battlePose.ts`, driven by `lastActionResult` until the next command / tool phase. Hit-feel uses `hitFeel` on the snapshot plus sequencer hit-stop (`BATTLE_HITSTOP_MS`) and `battleJuice` SFX/shake.
- Battle backdrop priority is owned by `resolveBattleBackdrop` in `src/battle/battleBackdrop.ts`: explicit override → troop `previewBackgroundResourceId` → terrain tag at the battle location (`tileset.terrain` / `tileMeta.terrainTag` → `database.terrains[tag-1].battleBackgroundResourceId`) → forest field fallback. Night-sky / dimension-rift panoramas are rewritten to the forest field.
  - 지명 단계(jrpg-loop-1): 맵 `battleBackground`·기후·던전 이름이 모두 없을 때 맵 이름 낱말이 고른다(`placeNameBattleBackground` — 숲 낱말은 그대로 숲, 사막 → 사막, 마을·도시·항구·폐허 → 평원). 시간여행 변형 맵이 전부 숲으로 나오던 문제 수정. 낱말이 없으면 기존대로 숲.
  - 실내·던전 이름 단계(2026-10-29): 던전 이름 낱말에 무덤·고분·납골·감옥·미로·석굴·crypt·tomb·prison·labyrinth 를 더했다. 지명 단계도 못 정하면 실내 칩셋 맵(`interior`·`_rooms`·`manor`·`gym` 이름의 타일셋, 숲 이름 맵 제외)은 숲 대신 동굴 겹 배경(`interiorBattleBackground`) — 겹 배경 다섯(숲·평원·동굴·눈·사막) 중 막힌 공간에 가장 가깝다. 석조 던전·지하묘지·성 안 전용 겹 배경은 아직 그림이 없다.
  - 승리 창 돈 단위: 도트 글꼴의 「G」가 「6」으로 읽혀(「+37 G」→「+37 6」) 단위 글자만 `.battle-currency-unit` 으로 감싸 도트 결과 창에서 굵은 UI 글꼴·같은 높이로 그린다(`battleDirectorDom.ts` `currencyUnitNode`, `pixelWindows.css`). textContent 는 그대로다.
- Battle event conditions support switch/variable legacy conditions plus round cadence (`turn`, `onRound`, `everyRound`), `enemyHpBelow`, enemy/actor HP ranges, enemy/actor turn, and actor command. Round cadence pages are de-duplicated per page/round; `runOnce` keeps a page battle-wide single-shot even when its condition remains true.
- `battleResult` 페이지 조건은 `src/project/io/pageResolution.ts`에서 `session.battleResult`(직전 전투 처리 결과: `victory`/`defeat`/`escape`)와 비교해 실제 평가합니다. 필드 몬스터 처치 후 페이지 전환, 보스전 분기 등 RM2K3 "직전 전투 결과" 시나리오가 작동합니다. `battleResult`는 `PlaySessionLike`·`PlaySession`·save slot에 포함되며 `fork(battleResult=...)` 명령 분기와 동일한 SSOT를 씁니다.
- `simulate_battle` accepts `activeSlots` and strict-script `"switch"` commands, and returns first-sample `participatingActorIds`, `roundLogs`, and `eventLogs` for AI/tool assertions.
- Enemy battle actions are runtime rules, not editor-only data. `EnemyRecord.actions` is interpreted by `src/battle/runtime.ts` with priority weights, turn conditions, skill MP checks, and post-action switch effects; `skillIds` is only the normalized legacy projection.
- Item use is path-specific. Menu use (`src/player/playerItemUse.ts`) applies `hpRecovery`/`mpRecovery`, cures states from `healStateIds` plus remove-`stateEffects`, **inflicts add-`stateEffects` (2026-09-04)**, and teaches `learnedSkillId` (book items) without reading linked attack skills.
  - **Add-op state effects in the field menu (2026-09-04):** before this, menu use read only remove-ops (`healStateIdsOf`), so an item that grants a state was permanently "효과가 없습니다" outside battle even though the schema, the mutators and `applyItem` all supported it. `canApplyItemEffects` now also counts an add candidate the target does not yet carry, and `applyItemEffects` rolls the authored `chance` per effect. The field path has no equipment-resistance / state-resistance model, so it rolls the raw `chance` (battle's `applyStateEffects` additionally multiplies state resistance) and skips ids absent from `database.states` — a deleted state id must not be planted into the session. A roll that fails leaves `changed=false`, so the shared `commitSuccessfulUse` never runs and no copy is consumed. Contract: `test/playerItemUse.test.ts` (guaranteed inflict consumes / already-carried refuses / zero-chance keeps the copy). Battle use (`applyItem` in `src/battle/runtime.ts`) prefers native medicine recovery/state cures when `type` is `medicine` or recovery/heal fields are present; `special` (and equipment-typed) items invoke `activateSkillId ?? skillId`. Capture items stay on the capture path. Default catalog medicines are typed `medicine`, offensive throwables/`guard` as `special`, skill manuals as `book` with `learnedSkillId`, and key/material goods as `normalGoods` with `occasion:"never"`.
- Actor battlers must be built from live session state when available: levels, vitals, permanent parameter bonuses, current equipment, session-learned skills, state ids, and current party order. DB `initialEquipment` and level-learned/class-learned skills are fallbacks for editor/test starts.
- State records can expose structured `runtimeEffects` for action restriction, stat multipliers, battle-end removal, and turn HP damage. Runtime state behavior should prefer those structured fields and only use ontology/id fallbacks for legacy records, avoiding Korean display-string comparisons as rule authority.
- Battle end removes battle-only states before snapshots are handed back to session reward application. Session `actorStateIds` should be updated from the battle snapshot together with HP/MP and battle event state.
- Battle rewards are paid only for enemies that actually appeared in battle; unrevealed hidden troop members do not contribute EXP, gold, or drops.
- `system.rewardPolicy` can opt into `participationOnly` and `levelGapPenalty`. Omitted policy preserves legacy full-party EXP; participation-only filters EXP recipients by battle `participatingActorIds`; level-gap penalty compares actor level to collected enemy level and pays 50% EXP at a 5+ level gap and 10% at a 10+ gap.
- State-rate grades use the RM2K3 percentages A=100, B=80, C=60, D=40, E=20. Newly created actors seed `state_death` and `state_poison` at C; new enemies/classes seed `state_death` at C. Other omitted rates mean 100% effect chance (no extra resistance), so beneficial states do not randomly fail. An explicitly persisted empty rate map remains empty for stable project round trips.
- Runtime equipment effects are aggregated from authored equipment fields already in the DB shape. `effectFlags.doubleAttack` resolves attack commands twice, `elementalDefenseIds` halves matching elemental damage, and `stateDefenseIds` with `stateDefenseMode:"resist"` plus `stateResistanceChance` can block state infliction. Do not invent new equipment effect fields without updating schema, editor, runtime, save expectations, and tests together.

## Starter hero battle sheets (2026-08-29)
- 액터 6인의 전투 시트(`public/assets/generated/starter/hero-0{1..6}-battle.png`)는 **144×384 = 48px 셀 3열×8행**이다. `battleFieldDom.ts` 의 `actorBattleImage` 가 `battle-actor-sprite` 로 심고 `applyBattlerPose` 가 `backgroundPosition` 을 **X 와 Y 둘 다** 움직인다. 프레임 표의 정본은 `src/battle/battlePose.ts` 의 `POSE_FRAME` 이고, 런타임·계약 테스트·생성기(`scripts/asset-gen/battlerPrompt.mjs` 의 `POSES`)가 같은 좌표를 본다.

  | | 열 0 | 열 1 | 열 2 |
  |---|---|---|---|
  | **행 0** | idle | attack | hit |
  | **행 1** | defend | dead | 예약(victory, 비어 있음) |
  | 행 2~7 | 투명 | 투명 | 투명 |

  2026-08-29 까지는 Y 가 항상 0 이라 `defend` 가 idle 칸을, `dead` 가 hit 칸을 돌려 썼다. 행 1 에 전용 그림이 들어가 5포즈가 5칸을 쓴다. 행 2~7 은 계속 투명으로 비워 둔다 — 뭔가 그려 두면 시트를 읽는 사람만 속는다.
- 서 있는 네 포즈(idle/attack/hit/defend)는 **왼쪽을 보는 사이드뷰 전투 포즈**여야 한다. 파티는 오른쪽에 서서 왼쪽 적을 마주보므로, 오버월드 걷기 시트의 정면·후면 프레임을 그대로 넣으면 안 된다(회귀 전 실측: 4장 모두 뒤통수 보행 프레임이라 48px 셀에서 내용이 23~31px 로 떠 있고 위아래 여백에 인접 행 잔상이 줄로 남았다). 각 프레임은 셀을 꽉 채우고 무기·실루엣으로 직업이 읽혀야 한다. `dead` 만 예외로 **누운 그림**이라 세로가 짧고(실측 fill 29~32%), 그래서 생성기가 셀 **바닥에 붙인다**(`bottomAlignFrame`) — 정사각 크롭이 세로 중앙에 놓으면 시체가 공중에 뜬다.
- 계약 테스트는 `test/heroBattleSheetContract.test.ts` 다: 시트 크기, 5포즈 각 칸의 불투명 픽셀 수 하한, 행 0 세 칸의 픽셀 차이, **행 1 의 실루엣 차이**(defend↔idle, dead↔hit, defend↔dead 를 마스크 XOR/합집합으로 재고 20% 하한 — 행 0 칸을 복사해 넣으면 걸린다), 행 1 열 2 가 비어 있는지, **행 2~7 전체가 투명한지**, 서 있는 포즈 중 최대 실루엣이 셀 높이의 90% 이상인지, `dead` 가 바닥에 붙었는지를 검사한다. 회귀 시점 원본 4장은 채움 조건에서 4/4 실패했다.
- 예전에 있던 "행 0 바로 아래 8px 띠가 투명" 가드는 **없앴다**. 그건 Y 가 항상 0 이라는 전제의 오슬라이스 방어선이었고 행 1 을 쓰면 반드시 깨진다. 대신 방어선을 그림에서 **산식**으로 옮겼다: `test/battlerPoseFrame.test.ts` 가 5포즈의 `backgroundPosition` 문자열을 정확히 단정한다. 0 에는 음수 부호를 붙이지 않는다 — CSSOM 이 `-0px` 를 `0px` 로 정규화한다(실측: happy-dom).
- 전투 화면의 아군 스프라이트 위아래에 보이는 연한 가로선은 **시트 오슬라이스가 아니다** — `battleFieldDom.ts` 가 배틀러마다 붙이는 `.battle-actor-platform` span 이다. 교체 전후 스크린샷에 동일하게 있으니 이걸 잡상 버그로 추적하지 말 것.
- 시트 규격은 `src/assets/resourceSlicing.ts` 의 `battleCharset` 이 정본이다: 48px 셀 `columns: 3, rows: 8, count: 24, sheetWidth: 144, sheetHeight: 384`. `imageSpec` 이 `sheetWidth/sheetHeight` 를 `expectedWidth/expectedHeight` 로 승격시키므로 **144×384 가 아닌 전투 캐릭터셋은 리소스 매니저 import 에서 거부된다**(`resourceManager.ts` 의 `validateResourceDimensions`). chipset·charset·battleWeapon 과 같은 취급이다. 사본이 `scripts/legacy-db-resource-root/catalog.mjs` 에도 있고 `test/resourceProfiles.test.ts` 가 두 사본의 동일성을 강제한다.
- 재생성 경로는 `scripts/asset-gen/gen-hero-battle-grok.mjs`(grok `image_gen` → 마젠타 키잉 → 48px 축소 → 셀 합성). `--tag`, `--only=hero-02,hero-04`, `--poses=defend,dead` 로 프레임 단위 재생성이 되므로 30장을 매번 다시 뽑지 않는다. 중간 산출물은 `.omo/asset-gen-tmp/` (gitignore).
- 기본 동작은 **병합**이다: 출력 PNG 가 있으면 읽어서 **이번에 성공한 셀만** 덮어쓴다. `--fresh` 로 전체 재합성. 병합할 때 셀을 먼저 투명으로 비우고 합성한다 — `Jimp.composite` 는 알파 블렌딩이라 그냥 얹으면 새 프레임의 투명 여백으로 이전 포즈 실루엣이 비친다. hero-01~04 의 행 0 은 번들 캐릭터셋에서 잘라낸 승인된 그림이므로 캐시 프레임으로 채우지 않는다(그러면 그 그림이 조용히 교체된다). 그래서 플랜의 `promptVersion` 이 `bundled-charset-extract-v1+grok-row1-v1` 처럼 두 패스를 함께 적는다.
- 새 포즈를 그릴 때 **마진 게이트**를 통과해야 한다: 피사체가 1024px 원본의 네 변에 닿으면 테두리에서 시작하는 flood fill 이 막혀 JPEG 로 번진 마젠타가 살아남고 48px 에서 분홍 프린지로 굳는다. `dead` 처럼 가로로 긴 포즈는 프롬프트에서 "더 작게 그려 네 변에 여백을 남겨라" 를 명시해야 통과한다(실측: 안 넣으면 content 1024×535 로 좌우 변에 닿아 실패).
- `processSprite(input, output, size, filter?)` 의 네 번째 인자는 축소 필터이고 기본값은 기존 호출자를 위해 `RESIZE_NEAREST_NEIGHBOR` 그대로다. **48px 전투 프레임처럼 20배 이상 줄일 때만 가중 평균 필터를 넘긴다** — 니어리스트는 셀당 한 픽셀만 찍어 칼날 같은 얇은 형태를 잃고 JPEG 노이즈를 굳힌다(실측: 48px 결과에 705색). 16~96px 아이콘·몬스터는 축소율이 작아 니어리스트가 여전히 가장 선명하므로 기본값을 바꾸지 말 것.
- 증거 스크린샷은 `verify-shots/runtime-qa-{before,after}/` (`node scripts/runtime-qa.mjs --scenario battle`, 시나리오는 `scripts/qa/runtime/battle.scenario.mjs`).

## Per-actor back battlers (2026-08-29)
- 후면 구도 스킨(`BATTLER_PLACEMENTS[...].partyFacing === "back"`, 포켓몬 등)은 여태 파티 전원에게 **`bskin-ally-creature-back` 한 장**을 돌려 줬다 — 어느 액터를 넣어도 같은 보라색 생물이 뒤통수를 보였다. 액터마다 하나씩 그려 끊었다: `public/assets/generated/battle-skins/sprites/hero-0{1..6}-back.png`, 리소스 id `generated-actor-hero-0N-back`.
- **규격은 712×712 통짜 이미지**다(기존 `ally-creature-back.png` 실측치). 3×8 전투 캐릭터셋이 **아니므로** `oprnGeneratedAssetPlan.json` 에 넣지 않았다 — 기존 `bskin-*` 스프라이트가 전부 리졸버 전용이고, 플랜에 넣으면 `battleCharset` 규격(144×384)으로 검증돼 거부된다. 등록 지점은 `src/assets/generatedAssetResourceResolver.ts` 한 곳이다.
- 선택 순서는 `skinPartySpriteUrl` 과 `actorNode`(`battleFieldDom.ts`)에 있고 **네 단계**다. 위에서 먼저 맞는 것을 쓴다:
  1. `actor.speciesId` 가 있으면 종족 그래픽(파티 몬스터). 뒷모습보다 우선한다.
  2. `partyFacing === "front"` 면 저작된 전투 시트(`actor.battleCharacterResourceId`).
  3. `partyFacing === "back"` 이고 `generated-actor-<slug>-back` 이 **리졸브되면** 그 액터의 뒷모습. `data-actor-back-battler="true"` 가 붙는다.
  4. 나머지는 예전 공용 폴백(포켓몬은 `bskin-ally-creature-back`, 그 외는 전사/마법사 두 장 교대).
- 슬러그는 **`battleCharacterResourceId` 에서 유도**한다(`generated-actor-hero-03-battle` → `generated-actor-hero-03-back`). 스키마에 필드를 더하지 않은 이유: 뒷모습은 같은 인물의 다른 시점이라 파생 관계가 이미 id 에 있고, 필드를 더하면 스키마·에디터·직렬화·픽스처가 다 따라와야 하며 두 칸이 어긋날 여지도 생긴다. **id 를 만들었다는 것만으로 쓰지 않는다** — 리졸브까지 성공해야 3단계로 간다(안 그러면 없는 파일을 `src` 에 박는다).
- 계약 테스트는 `test/battleFieldAllySprite.test.ts` 다: 액터별로 어느 파일이 붙는지, 6인이 서로 다른 파일을 쓰는지, 슬러그를 못 뽑는 시트와 리졸브 안 되는 슬러그가 공용 폴백으로 떨어지는지, 정면 스킨은 저작 시트를 그대로 쓰는지. **렌더 성공만 보면 회귀가 조용히 난다** — 뒷모습이 빠져도 공용 한 장으로 그려지긴 하기 때문이다.
- 재생성 경로는 `scripts/asset-gen/gen-hero-back-grok.mjs`. 출하된 전투 시트의 **idle 셀을 384px 로 확대해 세션 cwd 에 `reference.png`** 로 깔고 grok 이 그 파일을 읽어 인물을 고정한다(자세는 유지, 시점만 180° 돌린다 — `REFERENCE_BACK_VIEW`). 캐시는 두 단계다: 처리 완료 스탬프가 있으면 출하만 다시 하고, 세션의 `raw.png` 만 있으면 **생성을 건너뛰고 후처리만** 다시 돌린다(파이프라인을 고쳐 재시도할 때 3분짜리 생성을 다시 태우지 않는다).
- 프롬프트에서 실패한 두 가지가 프롬프트로 못 박혀 있다:
  - **정면이 나온다.** 참조 컷이 정면이라 모델이 그걸 거의 그대로 베꼈다(실측: 눈·코·입이 다 보이는 정면 3/4). 공통 `NEGATIVE` 에는 "정면 **보행** 스프라이트 금지" 만 있어 정면 **전투** 포즈를 아무것도 막지 않았다. 그래서 (a) 시점 요구를 참조 문단보다 **앞에** 한 번, 저장 지시 바로 **앞에** 한 번 더 두고, (b) `NEGATIVE_BACK` 으로 얼굴·눈·정면·측면 프로필을 명시적으로 금지하고, (c) `who` 가 정면 기준 서술임을 알려 카메라를 앞으로 끌어당기지 않게 했다.
  - **세로를 꽉 채운다.** "여백을 남겨라" 를 두 번 강화해도 content 높이가 1024/1024 로 나왔다. 프롬프트로 싸우지 않고 `padWithBackground()` 로 원인을 없앤다 — 원본 주위에 배경색 띠를 8% 두르면 flood fill 이 네 방향 모두 배경에서 출발한다.
- `padWithBackground` 는 **순수 `#FF00FF` 가 아니라 원본에서 샘플링한 배경색**으로 덧대야 한다. `processSprite` 는 배경 기준색을 **테두리 중앙값**에서 뽑으므로(`sampleBackground`, 이 목적으로 export 했다), 순수 마젠타로 덧대면 기준색이 순수 마젠타로 바뀐다. 모델이 칠하는 마젠타는 그것과 꽤 다를 수 있어(실측: `rgb(216,39,217)`, 거리 67 > 허용 오차 62) flood fill 이 **덧댄 띠에서 멈춘다**. 그러면 결과물이 마젠타 사각 덩어리인데도 전체 keyed 비율이 띠 면적만으로 26% 를 찍어 게이트를 통과했다. 그래서 게이트를 하나 더 뒀다: **띠를 뺀 원본 영역 안에서** 지워진 비율(`MIN_INNER_KEYED` 15%) — 성공 컷은 51~72%, 실패 컷은 0.0% 였다.
- 마젠타 프린지를 잴 때 쓰는 거친 판정식(`r>140 && b>140 && g<110 && …`)은 **보라색 피사체에서 거짓 양성**이다. 마도사(hero-03)의 뒷모습은 2134 픽셀이 걸리지만 전부 로브·머리의 연보라이고, 실제 배경색 `rgb(247,52,218)` 과 허용 오차 안에 있는 픽셀은 **0** 이다. 프린지 판정은 그 이미지의 **실제 배경색**과의 거리로 해야 한다.
- 미러링 주의: 포켓몬 스킨은 아군 스프라이트를 `transform: scaleX(-1)` 로 렌더한다(`src/styles/runtime/battle/18-pokemon-layout-redesign.css`). 그래서 원본은 머리가 **좌상단**을 보게 그리고(`COMPOSITION_BACK`), 미러링 후에 우상단 적을 보는 방향이 된다. 부작용으로 손 좌우가 뒤집혀 정면 시트와 무기 손이 반대가 된다 — 후면 구도에서만 보이는 화면상 차이이고, 두 시점은 서로 다른 스킨 경로라 한 화면에 같이 서지 않는다.

## Battle input and visibility P0 contract (2026-07-30)
- `battleDom.ts` owns one `commandCursorIndex` for the current root/submenu. Arrow keys update that index, `data-battle-command-cursor="true"`, roving `tabIndex`, `aria-current`, and DOM focus together; Z/Enter clicks that same button. Focus changes update the index. Do not restore an attack-only confirm path or CSS `:first-of-type` selection. Root keydown handling records the actual `KeyboardEvent` in a `WeakSet`; the window fallback must skip that same event even if synchronous rendering detached its original button target. A `root.contains(event.target)` check alone is insufficient and caused Enter to open a submenu and immediately activate its first entry.
- Cancel remains a stack: X/C/Escape closes the current submenu first, or cancels target selection back to the command root. A menu-key change resets the command cursor to its first enabled non-preview button; disabled/preview-only rows are excluded.
- Target selection is field-centric **in the classic ui-style**: no duplicate target prompt or enemy-button list, and the message window carries only concise controls. The selected field enemy always owns the ring/brackets and DOM focus. **The gameplay runtime is keyboard-only (director decision, 2026-08-03)** — classic battle commands and field targets deliberately pass pointer events through (`battle.css` keyboard-only rule); Z/Enter drives buttons via `.click()` dispatch. **Pokemon ui-style exception (2026-08-02 adversarial review §11):** command and target buttons accept pointer clicks, and the bottom band keeps a target menu synchronized with the field ring. Duplicate enemy display names receive stable 1-based suffixes in the enemy HUD, target prompt, and target buttons. Submenu Back and target Cancel are direct command-panel footer controls outside the scrollable list, above the key-hint footer. The message window shows a short situational line ("○○을 노린다").
- Canonical generic `cmd_attack`, `cmd_skill`, and `cmd_item` labels resolve through project terms even when old class data retains stale generic names. Custom skill-subset command names remain authored data. The common auto control is labelled `자동 (A)` in the Korean runtime/reference surface.
- **배틀러 배치(`BATTLER_PLACEMENTS`, `src/player/battleFieldDom.ts`)는 저작 y = 노드의 바닥이다.** 노드가 `translate(-50%, -100%)` 로 앉고, 좌표계는 필드에서 `--battle-stage-inset-top`(rm2000 8px / 나머지 10종 48px) 만큼 들어간 배틀러 그룹 박스의 백분율이다. 따라서 스프라이트 상자가 큰 스킨은 y 가 작을 때 **필드 위로 잘리고**(`.battle-field { overflow: hidden }`), 백드롭 그라디언트가 필드 높이 33% 에 지평선을 두므로 발(이미지 bottom)이 그보다 위면 몬스터가 하늘에 뜬 것으로 보인다. 2026-08-28 실측으로 6종을 정정했다: rm2003 78→96(두 줄 모두, 아군도 같은 줄 — 사이드뷰 대치 구도), pokemon 다마리 분기 90→100, chrono 48→86, ff 76→82, mother 62→84, mv 86→96. rm2003 의 안전 구간은 90..104 뿐이다(앞줄 상단 ≥ 필드 상단, 뒷줄 바닥 ≤ 필드 바닥).
- **스킨 CSS 에서 `.battle-enemy` 의 `left`/`top` 을 `!important` 로 고정하면 안 된다.** `_mv.css`·`_rm2000.css`·`_dragonquest.css` 가 "단일 적을 가운데" 목적으로 한 점(`left: 50%` + `top: NN%`)에 고정하고 있었는데, 그 상수가 **다마리 트룹 전체를 같은 자리에 쌓아** 3마리가 한 마리로 보였다(실측: 세 rect 가 완전히 동일). 배치 함수가 이미 단일 적을 x=160(=50%)에 두므로 세 선언 모두 제거했고, 배치는 `--battle-node-x/y` 하나로만 정한다. 겹침은 이제 `battlerGeometry` 의 중심 거리 축이 잡는다(더 작은 스프라이트 상자의 25% 미만이면 실패).
- 적 이름표·HP 게이지는 공용 노드(이름 18px, `.battle-enemy-hud { min-width: 104px }`)라 **적 간격이 좁은 스킨에서는 옆 적 것과 겹친다**. mv 는 간격을 44→52 로 넓히고 `_mv.css` 에서 자기 스프라이트 열 폭(60px, 이름 10px)으로 좁혔다.
- MV is a front-view template, not a color-only compact-HUD variant: 448px field/party + 192px command rail, field row above a four-column party status row, command host on the full right rail. The shared compact layer uses later `!important` rules, so `_mv.css` must reassert its field/host/party/message placement with matching `!important` declarations and style the current `.battle-actor-status` DOM (not legacy `.battle-actor`). The host is layout-only (`pointer-events:none`); the visible panel and field enemies receive pointers.
- Browser regression evidence is split by behavior: `battle-keyboard-input.spec.ts` must drive the real test-play window with keyboard only and prove root cursor/focus movement, submenu confirm/cancel, and target confirm/cancel without pointer clicks. `battle-skins-visual-qa.spec.ts` covers layout: command phase asserts no command/party rectangle intersection and zero visible command/status text intersections; target phase uses `document.elementFromPoint()` at the enemy center and requires the hit to be the enemy or its descendant. `qa-pokemon-dom.spec.ts` uses the current Scarloxy starter species, proves a complete monster-party attack changes HP and returns to actor command, and checks root-command label intersections at 375/768/1280 widths. At widths up to 480px the Pokemon surface hides the keyboard-only hint; pointer-capable commands remain available. These focused Playwright tests must pass in addition to overflow checks.

## 배틀러 idle 애니메이션 (2026-08-30)

2026-10-02 정정: 옛 painted 몬스터 idle 3장은 폐기했다. native 적 140종의 9포즈와 대기 루프는 `pixelEnemySheets.ts`가 소유한다. 아래 영상 idle 경로는 액터용이다. 자세한 현재 자산/호환성 계약은 [공용 몬스터 폐기](native-enemy-retirement.md).

- 전투 화면에서 움직이는 것이 이펙트·플래시·셰이크뿐이라 아무 일도 없는 동안 배틀러가 정지 그림이었다. 이제 **카탈로그에 등록된 배틀러만** 제자리 idle 애니메이션이 돈다. 정본은 `src/assets/battlerIdleAnimations.ts` 하나다. 등록되지 않은 리소스 id 는 지금까지의 정적 렌더 그대로다 — 몬스터 그래픽이 140여 종이라 옵트인이 아니면 유지 비용이 폭발한다. **필드 적(`.battle-enemy-image`)은 idle 스트립을 쓰지 않는다.** 스트립은 영상에서 키잉한 프레임이라 반투명 픽셀이 섞이고, CSS 가 `object-position: -99999px` 로 정적 `src`(원본은 mid-alpha 0%)를 밀어 그 스트립만 보여 몬스터가 반투명해 보였다. 액터 시트와 후면 액터 idle은 그대로다. 일반 이미지 몬스터는 native 초상을 쓴다.
- **두 티어.** 성질이 다른 두 배틀러 경로를 각자의 좌표계로 돌린다.

  | 티어 | 대상 | 셀 | 좌표 | 소스 |
  |---|---|---|---|---|
  | `image-strip` | 후면 액터 (`<img>`) | 290×280 (표시 상자 비율) | 백분율 | 영상 클립에서 프레임 추출 |
  | `sheet-cell` | 정면 액터 전투 캐릭터셋 (`.battle-actor-sprite`) — 2026-09-03 부터 **192px 고해상도 짝**(`starter/hires/idle/`) | 192px(원본 48px 를 xBR 4배) | px | 절차 생성 + 결정적 업스케일 |

- **왜 `<img>` 를 span 으로 바꾸지 않았나.** 스킨별 width/height `!important` 규칙(적 56×64, 포켓몬 148×148)은 intrinsic 크기를 가진 치환 요소를 전제로 걸려 있고, rect 프로브(`scripts/lib/runtimeQaRun.mjs`)·`naturalWidth` 대기(`scripts/capture-ice-grand-adventure.mts`)·`src` 계약(`test/battleEnemyGraphicFidelity.test.ts`)이 모두 이 엘리먼트를 본다. 그래서 `<img>` 와 `src`(정적 원본)를 그대로 두고, CSS 가 `object-position: -99999px` 로 **내용 이미지만 상자 밖으로 밀어** 배경 스트립을 보이게 한다. 치환 요소의 내용은 콘텐츠 상자에서 잘리므로 그려지지 않고, 배경은 정상적으로 칠해진다(브라우저 실측). `opacity`/`filter` 는 배경까지 함께 지우므로 쓸 수 없다.
- **왜 `steps(N, jump-none)` 인가.** 기본 `steps(N)` 은 첫 프레임을 건너뛴다. `jump-none` 이라야 0% 와 100% 를 모두 포함해 N 프레임에 N 번 멈춘다(실측: 8프레임에서 1/7 = 14.2857% 간격).
- **백분율 함정.** `background-position` 백분율은 (엘리먼트 폭 − 배경 폭)에 대해 계산된다. 배경이 N배 넓으므로 `0% → 100%` 가 곧 첫 → 마지막 프레임이다. `-100% × N` 으로 밀면 배틀러가 상자 밖으로 나가 **화면에서 사라진다**(처음 그렇게 썼고 브라우저에서 잡혔다).
- **전투 방식 3종은 자료집 시스템 탭에서 고른다 (2026-09-03, 감독 지시 "정면식·측면식·몬스터식").** 활성 스킨은 `ACTIVE_BATTLE_SKIN_IDS = ["pokemon", "rm2000", "rm2003"]` — 드롭다운 라벨은 「흰 창 · 박스 HUD」(몬스터 대치) · 「유리 창 · 정면 필드」(rm2000) · 「유리 창 · 측면 필드」(rm2003). 라벨에 타사 제품·프랜차이즈 이름은 못 쓴다(`test/detsukuruBrandStrings.test.ts`, 법무). 위치: 자료집 → 시스템 → 「전투 규칙」 카드 → 「시작 설정」의 「전투 UI 스타일」(`db-field-system-battle-ui-style`). 계약: `test/battleSkinRegistry.test.ts`, e2e `test/e2e/battle-skin-trio-select.spec.ts`(드롭다운 항목 셋 + 각 방식으로 전투 진입).
  - **rm2003 = 측면 전투.** 오전에 rm2000 으로 풀리던 옛 id 를 같은 날 측면 스킨으로 되살렸다(`LEGACY_SKIN_ALIASES` 에서 빠짐, `classic` 만 남음). 적은 왼쪽 두 줄(y 112/124, 간격 48), 아군 전투 시트(48px 셀, 고해상도 짝)는 오른쪽 사선 열(x 220+22i · y 84+25i, 발끝 기준 1.25 배)에 서서 마주 본다 — `BATTLER_PLACEMENTS.rm2003`. 첫 판 간격 18/18 · 1.35 배는 넷이 한 덩이로 겹쳤다(실측). 발 비율 픽스처 `battleEnemyFeetRatios.json` 은 `scripts/qa/measure-battler-feet.mjs --skin=rm2003 --write=1` 로 잰다(하네스 qa-back-battler.html, 3마리 troop_bat_swarm).
  - **유리 HUD 는 한 파일을 두 스킨이 나눠 쓴다.** `_rm2000.css` 의 205 개 선택자를 `[data-battle-skin="rm2000"]` → `[data-battle-skin-family="glass"]` 로 바꿨다(특정도 동일). 레지스트리 `family: "glass"`, `battleDom` 이 루트에 `data-battle-skin-family`(묶음 없으면 id)를 심는다. `_battlers.css` 의 콩알 크기 강제 규칙(`:not(:where(…))`)과 `17-sprint-a-polish` 의 HP 노출도 묶음으로 제외/포함한다. 구도만 `_rm2003.css` 가 뒤에서 덮는다(타격 방향 가로 `--hit-dir`, 시트 배율, 적 깊이 `z-index: var(--battle-depth)`). 정면 전용 lunge/knockback(05-poses-motion 의 `[data-battle-skin="rm2000"]`)은 묶음이 아니라 rm2000 에만 남겨 측면은 공용 가로 모션을 쓴다.
- **전투 연출 5종 (2026-09-03, "전투가 너무 심플하다" 후속).** 한 번의 타격이 「대사 + 이펙트 1장 + 숫자」였던 것을 다섯 층으로 늘렸다. 설계 노트 `docs/superpowers/specs/2026-09-03-battle-effect-hires-design.md` 「후속 — 연출」 절.
  - **뒷모습 파티(rm2000).** `battleFieldDom` 배치표의 rm2000 이 `partyFacing: "back"` 이 되어 액터별 back 배틀러(290×280)가 필드 하단에 선다. 슬롯은 `RM2000_PARTY_SLOTS`(인원수별, 가운데 적 자리를 비움), 발끝 y=160. 상자 크기는 `_rm2000.css` `[data-party-facing="back"]` 규칙. 레지스트리 `showAllySprites: true`. 계약: `test/battleFieldAllySprite.test.ts`, `test/battleEnemyPlacementGeometry.test.ts`.
  - **타격 세기(`src/player/battleHitIntensity.ts`).** 피해/최대 HP 비율로 graze(<8%)·normal·heavy(≥30% 또는 급소)·crushing(≥60% 또는 막타). `battleDom.onDamageFeedback` 이 `applyHitIntensity` 로 대상 노드에 `data-hit-intensity` + `--hit-knockback/--hit-squash`, 루트에 `--hit-punch` 를 심고, heavy 이상은 `battle-field-punch`(`.battle-field` 의 `scale` transition — animation 슬롯은 흔들림이 쓴다)와 화면 흔들림(`flashBattleField(root, kind, intensity)`, 진폭 `--battle-shake-x/y`)을 건다. **넉백·찌그러짐은 juice 키프레임 안에 있다**(`battle-juice-hit/critical`, `rm2000-juice-hit/critical`) — 노드의 `animation` 이 정적 `.battle-motion-knockback` transform 을 이기기 때문이다. 방향은 `--hit-dir-x/y`(기본 적 (-1,0)·아군 (1,0), rm2000 은 적 (0,-0.45)·뒷모습 파티 (0,0.45)).
  - **격파.** 페이드 대신 `battle-death-dissolve`(하얗게 타올라 위로 흐려짐) + `spawnDeathShards`(조각 12개, 인덱스 결정적, `.battle-death-shard`). 조각 출발점은 `offsetHeight`(레이아웃 px)로 잰 몸통 중심 — `getBoundingClientRect` 는 무대 배율이 곱해져 머리 위로 올라갔다(실측). 숨쉬기 일시정지 규칙은 `.defeated` 를 제외해야 dissolve 가 멎지 않는다.
  - **적 예고.** `planEnemyActionBeats` 가 `windup`(300ms × weight) → impact(lunge) → recover 세 비트를 낸다(`ENEMY_WINDUP_MS`). `battle-motion-windup` 은 살짝 키우고 어둡게. 모션 규칙은 `.battle-scene[data-battle-skin] …` 로 (0,5,0) — 스킨의 `.battle-scene[ui][skin] .battle-enemy { transform }` (0,4,0) 에 지지 않기 위해서다. rm2000 은 적이 아래로 내리찍고 뒷모습 파티는 위로 뛰어든다.
  - **앰비언트.** idle 스트립이 없는 적 이미지는 `battler-breathe`(`scale` 속성, 2.6초, 적마다 `--breathe-delay` 위상)로 숨 쉬고, `.battle-backdrop` 은 38초 주기로 4% 드리프트한다. 둘 다 감속 모드에서 꺼진다.
  - **연출 합성(`BattleAnimationRecord.followUps`).** `{ animationId, startFrame }[]` — 본체가 startFrame 에 닿으면 같은 앵커에 후속을 겹쳐 시작한다(`battleAnimationDom.scheduleFollowUps`, 본체 엘리먼트 안 `.battle-animation-followup` — `inset:0; position:absolute` 가 없으면 시트 아래 240px 로 밀린다(실측)). 전체 길이는 `battleAnimationChainDurationMs`(`src/battle/animationTiming.ts`, 규칙 층이라 DOM 없음)이고 스냅샷 `durationMs` 로 실려 시퀀서가 `recoverMsForAnimation` 으로 recover 비트를 늘린다. 카탈로그 `followUps` 로 fire-burst→smoke-vanish@6 등 8종이 잔향을 갖는다. 계약: `test/battleAnimationFollowUps.test.ts`.
  - **대상 플래시는 SVG 필터다(`src/player/battleFlashFilter.ts`).** `flash.target === "target"` 이면 `.battle-animation-target-flash` 아래 `.battle-enemy-image/.battle-actor-image/.battle-actor-sprite` 에 `filter: url("#battle-flash-tint")` 가 걸린다(05-poses-motion.css, 특정도 (0,6,0) — 스킨의 `filter: none` (0,5,0) 을 이긴다). 필터는 `feFlood(var(--battle-flash-color)) → feComposite(in, SourceAlpha) → feComposite(over, SourceGraphic)`: 색을 그려진 알파로 오려 원본 위에 섞는다 — RM2000 의 대상 플래시 산식이고 정적 원본·idle 스트립·48px 시트 어느 티어든 따른다. 예전 `::after` 상자 오버레이는 투명한 노드 상자를 통째로 밝혀 슬라임 둘레에 사각형이 떴다(실측). `feFlood` 의 var() 는 **feFlood 의 조상**(씬 루트)에서 풀리므로 `battleAnimationDom.applyTimingEffects` 가 루트에도 색 변수를 쓴다. 정의는 `mountBattleScene` 이 루트에 한 번 심는 `svg.battle-fx-defs`.
  - **타이밍 효과는 `durationFrames` 창 동안 산다(`animationTiming.activeTimingEffects`).** 플래시·흔들림 클래스가 시작 프레임에만 걸려 4~8 프레임짜리가 한 프레임(100ms)만 보였다. 같은 종류가 겹치면 나중에 시작한 것이 이기고, 비정상 durationFrames 는 한 칸이다. 계약: `test/battleAnimationTimingEffects.test.ts`.
  - **rm2000 적 정보 카드는 한 장이다.** 이름표·상태 배지·HP 줄을 `.battle-enemy-chrome` 유리 카드 하나(≈40px)로 묶고 `top: calc(100% - 22px)` 로 스프라이트 투명 여백에 올린다. 뒷모습 파티(머리 = 필드 78%)와 발밑 카드(60px)가 겹쳐서다. 적 y 는 접지 띠 게이트(`test/fixtures/battleEnemyFeetRatios.json`)로 고정이라 카드 쪽을 줄였다. 홀수 px·`!important` 리터럴(주석 포함)은 `test/battleRm2000PixelGrid.test.ts` 가 막는다.
  - **캡처.** `probe-battle-anim-frames.mjs --beats=1 [--enemy-hp=6] [--beats-confirms=4]` 가 연출 표식(넉백·펀치·조각·예고·후속)이 바뀔 때마다 한 장씩 `beats/` 에 찍는다. 라운드는 파티 전원이 명령을 넣어야 풀리고, 게이지 흐름에서 적의 턴은 자동 명령을 멈춘 뒤에 온다.
- **영웅 48px 시트는 고해상도 짝으로 그린다 (2026-09-03).** `src/assets/battlerHiresSheets.ts` 카탈로그가 `generated-actor-hero-0N-battle`(+레거시 `hero`)을 `starter/hires/hero-0N-battle.png`(576×1536, 192px 셀)로 보내고, `battleFieldDom.actorBattleImage` 는 등록된 시트면 그 URL 을 쓰며 `data-rendering="smooth"` 를 심어 `image-rendering: auto` 로 축소한다(01-scene-base.css, rm2003 스킨은 자기 pixelated 규칙을 다시 덮는다). **화면 크기는 그대로다** — `background-size` 가 `48 × 2 × 열/행` 논리 px 로 고정돼 있어 시트 해상도와 무관하다. 밀도만 0.5 → 2.0 으로 몬스터(1.9)와 같은 급. 시트는 `scripts/asset-gen/gen-battler-hires-sheets.mjs` 가 `scripts/lib/pixelUpscale.mjs`(xBR 2배 커널 ×2, 이미지 밖은 가장자리 복제 — 투명으로 보면 칸에 잘린 검 끝이 둥글려진다)로 **셀 단위** 로 키운다. 셀 단위라 idle 스트립 프레임 0 == 시트 idle 칸 계약이 4배에서도 성립한다. 등록되지 않은 시트(사용자 저작 캐릭터셋)는 지금까지처럼 원본을 pixelated 로 그린다. 내보내기: 이 경로들은 리소스 id 가 아니라 `webExportRuntimeAssets.ts` 의 조건부 그룹(`usesGeneratedHeroBattlers`)이 `runtimeAssets.json` 에서 싣는다 — 48px 원본 idle 스트립도 같은 그룹에 넣었다(예전엔 어디에도 실리지 않아 내보낸 게임의 사이드뷰 idle 이 빈 상자였다). 계약: `test/battlerHiresSheets.test.ts`.
- **포즈가 이긴다.** `sheet-cell` 티어는 idle 에서만 스트립을 쓴다. attack·hit·defend·dead 는 정적 시트의 `POSE_FRAME` 칸으로 즉시 돌아간다. 애니메이션은 `background-position-x` 만, 포즈 행은 인라인 `background-position-y` 만 건드려 롱핸드가 겹치지 않는다 — CSS 애니메이션이 인라인 스타일을 이기기 때문에 같은 롱핸드를 쓰면 포즈가 죽는다. 포즈 산식 계약은 `test/battlerPoseFrame.test.ts` 가 그대로 지킨다.
- **파일이름 규약.** 스트립은 원본과 **같은 파일명**으로 `public/assets/generated/starter/idle/` 아래 둔다. 그래야 배경 URL 이 원본 파일명을 포함해서 "이 배틀러가 자기 자산을 쓰고 있다" 를 재는 기존 부분문자열 계약(`test/battleFieldAllySprite.test.ts`)이 애니메이션에도 성립한다. 실제로 `hero-03-battle-idle.png` 로 뒀다가 그 계약이 깨지는 것을 먼저 확인했다.
- **프레임 간격은 실측값이다.** 영상 티어는 (루프 구간 프레임 수 ÷ 24fps ÷ 뽑은 장수): 슬라임 219ms, 박쥐 104ms, 골렘 62ms. 임의로 고르면 슬라임이 경련하고 골렘이 슬로모션이 된다. 절차 티어는 `BATTLE_ANIMATION_FRAME_MS`(120ms)를 그대로 쓴다.
- **세 번째 티어: 후면(뒷모습) 배틀러** (2026-08-31). 포켓몬·골든선 계열 후면 구도에서 아군은 `.battle-skin-actor-image` 로 그려지고, 액터별 뒷모습이 있으면 그걸 쓴다(`skinPartySpriteUrl`). 이 티어는 셀이 **정사각이 아니다**(290×280): 표시 상자가 `145px × 140px` 로 **가로가 더 넓어서**, 정사각 셀을 쓰면 가로를 상자폭에 묶는 산식이 칸 높이를 상자보다 크게 만들어 머리·발을 잘라낸다. 셀 종횡비를 상자에 맞춰 굽고, 브라우저 실측으로 렌더된 칸 높이(210.0px)가 상자 높이(210.0px)와 같은지 잰다. 런타임 코드 변경은 없었다 — 이 경로는 이미 `applyIdleAnimationToImage` 로 배선돼 있었고 에셋과 카탈로그 항목만 없었다.
- **프레임 선택의 1순위는 의상 색 충실도다.** 영상 모델은 클립이 진행되며 색을 흘린다. 실측: hero-01 첫 클립은 **파란 튜닉이 갈색으로 바뀌었고**, 루프 이음매만 보고 고른 초기 패킹이 그 갈색 프레임을 실었다 — 즉 "다른 옷을 입은 주인공". 색 집합 비교(팔레트 포함 여부)로는 안 잡힌다: 방패·검에 이미 파란 계열이 있어 1% 차이로 묻힌다. 색 **계열별 지분**(파랑·빨강·**녹색**·따뜻한색·밝은색·어두운색·luma)을 재되, **상대** 편차로 본다 — 상한과 실측값은 아래 계약 절에 있다. `green` 버킷이 없었을 때는 녹색 튜닉과 그것을 덮은 갈색 망토가 **둘 다 `warm`** 으로 묻혀 교체가 거의 드러나지 않았다.
- **의상을 프롬프트에 명시해야 한다.** 두 번째 재생성은 내가 드리프트된 프레임을 원본으로 착각해 "brown tunic" 이라 적어서 더 나빠졌다(편차 0.133). 원본을 직접 보고 "BLUE tunic, BLUE shorts, RED shoulder pads…" 로 못 박은 세 번째 클립이 편차 0.018 로 떨어졌다.
- **선택 제약은 네 개고, 넷 다 상대값이다.** 절대 상한은 이 티어에서 전부 틀린 계약이었다.
  1. **색: 원본에서 2% 이상 존재하는 성분의 상대 편차 ≤ 0.15.** 절대 편차(≤0.08)로는 지분이 작은 성분이 사라져도 통과한다 — 실측: hero-04 클립은 갈색 두건 망토가 자라 녹색 튜닉을 덮었는데 녹색이 피사체의 8% 라 절반이 덮여도 절대 편차 0.035 로 조용히 통과했다. 상대로 재면 0.42 다. **실측은 칸 0 이 아니라 테스트와 같은 전 칸 worst 로 적는다** — 칸 0 만 보면 실린 값이 실제보다 좋아 보인다. 전 칸 worst: 0.071 / 0.075 / 0.080 / 0.092. 상한 0.15 는 **불량 쪽에서** 정했다 (망토 0.42, 갈색 튜닉 0.999 → 가장 가까운 불량과 2.8배).
  2. **모션: 인접한 모든 칸의 변화 ≥ 2% — 최대값이 아니라 최소값으로 잰다.** 최대값으로 재면 8칸 중 한 쌍만 움직여도 통과한다. 실측: 초기 hero-01 패킹은 최대 1.9%·최소 0.01% 로 사실상 정지 화면이었고, `steps()` 는 같은 그림 위에서도 배경 위치를 옮기므로 런타임 검사로도 안 잡힌다.
  3. **루프 이음매 ≤ 평소 최대 걸음 × 1.5.** 절대 상한(2%)은 진폭이 큰 모션을 부당하게 떨어뜨린다 — 실측: hero-03 은 이음매 9.6% 지만 평소 걸음이 14.8% 라 눈에 안 띈다. 감길 때 튀는지는 **걸음 대비**로만 판정된다. 실린 값: 1.17 / 0.25 / 0.65 / 0.71.
  4. **머리: 머리 영역만(피사체 상단 30%) 같은 7버킷으로 재서 상대편차 ≤ 1.0.** 전신 지표는 **고개 돌림을 못 잡는다** — 실측: hero-04 v3 은 의상을 지키면서 고개를 돌려 얼굴을 보였는데 머리가 피사체의 일부라 전신 편차 0.125 로 통과했다. (그때 오른 초록은 "포즈에 따라 튜닉이 더 보인다"가 아니라 **머리띠에 생긴 밝은 녹색 이물**이었다 — 전신 지표만 보면 오진한다.) 같은 버킷을 머리 영역에 걸면 1.941 이다. 상한 1.0 의 여유는 **두 방향으로 따로 적어야 한다**: 알려진 불량 1.941 은 상한의 1.94배 **위**(`1.941/1.0`), 실린 칸 최악 0.665 는 상한의 1.50배 **아래**(`1.0/0.665`). 한 숫자로 뭉치면 산식이 틀린다. 실린 값: 0.526 / 0.167 / 0.337 / 0.665. **이 계약은 얼굴 검출기가 아니다** — 고개를 돌리면 잡히는 이유는 머리카락 지분이 무너져서이고(얼굴 구간 60~76 을 패킹하면 2.452, 주도 버킷 `green`), 머리색·살색 대비가 약한 배틀러에서는 덜 두드러질 수 있다. 실린 자산에서 실제로 잡아낸 결함은 머리띠의 밝은 녹색 이물이었다. **회귀 증명은 음성 픽스처로 고정했다**(`test/fixtures/battler-idle/hero-04-back-head-turned.png`): 실린 칸만 검사하면 상한을 2.0 으로 올려도 통과하므로, 한때 실렸던 결함 스트립을 픽스처로 두고 머리 계약이 그것을 떨어뜨리는 동시에 전신 색 계약은 통과시키는 것(0.125 < 0.15)을 CI 가 매번 확인한다.
- **루프가 안 닫히면 핑퐁으로 감는다.** hero-04 는 세 클립 모두 충실한 구간이 짧아 그 안에 호흡 한 주기가 안 들어갔다 — 어떤 연속 창도 이음매 계약을 통과하지 못했다(최선 1.68). 서로 다른 5칸을 `[a,b,c,d,e,d,c,b]` 로 되짚으면(최종 픽 `91,96,101,106,111` 핑퐁, 간격 5프레임 = 208ms) 이음매가 **정의상 한 걸음**이 되고, 충실한 구간 안에만 머문다. 패커의 `--pick` 은 중복 인덱스를 그대로 받는다.
- **드리프트는 클립마다 형태가 다르다.** hero-04 는 세 번 갈렸다: v1 은 갈색 두건 망토가 자라 녹색 튜닉을 덮었고, 망토를 금지한 v2 는 대신 **탠 가죽 하네스가 녹아 없어지고 녹색 튜닉이 치마처럼 길어졌으며**, 하네스까지 못 박은 v3 은 옷은 지켰지만 **고개를 돌려 얼굴을 보였다**(뒷모습 배틀러엔 색 드리프트보다 나쁘다). 그래서 프롬프트 잠금은 "없어야 할 것"(망토·후드)만으로 부족하고 **"있어야 할 것이 매 프레임 보인다"**(탠 하네스가 상체에 계속 보인다, 튜닉은 허리에서 끝난다)까지 적어야 한다. v3 에서 처음 고른 창(25~33)은 전신 색 계약을 통과했지만(0.125 < 0.15) **머리 계약에서 떨어졌다** — 실제로 고개가 돌아 귀·볼이 보이고 머리띠에 녹색 이물이 있었다. 같은 집계로 그 스트립의 머리 편차는 **전 칸 worst 1.941**(칸 4)이다. vitest 가 처음 보고하는 1.398 은 **위반이 나온 첫 칸**(칸 1)의 값이지 worst 가 아니다 — 실패 메시지의 첫 숫자를 그대로 문서에 옮기면 집계가 어긋난다. 그 스트립은 지금 음성 픽스처로 레포에 남아 있다. 머리 계약을 세운 뒤 클립 전체를 다시 훑어 머리가 깨끗한 구간(91~111)으로 옮겼다. 그 구간은 모션 진폭이 작아(최소 2.36%) 하한 2% 에 가깝지만 네 계약을 모두 통과한다.
- **정지 화면은 티어마다 다르게 되돌린다.** 감속 모드(`prefers-reduced-motion`)·고대비(`forced-colors`)·인쇄에서 `<img>` 티어는 밀어냈던 내용 이미지를 제자리로 돌려 **정적 `src`** 를 보여준다 — 영상에서 뽑은 프레임 0 은 원본과 같은 순간이 아니기 때문이다(실측: 슬라임 상대높이 0.313 대 원본 0.526, 그 순간 눌려 있다). 프레임 0 을 세워두는 것으로는 이전 화면이 되지 않는다. 48px 시트 액터는 절차 생성기가 프레임 0 을 원본 idle 칸과 픽셀 단위로 같게 만들므로 첫 칸에 멈추면 된다(`test/battlerIdleAnimation.test.ts` 가 픽셀 비교로 못 박는다).
- **칸의 종횡비를 지킨다.** `background-size` 의 세로는 `auto` 다. `100%` 로 묶으면 정사각 칸이 상자 종횡비(적 `56×64`, 실측 `180×210`)로 늘어나, 정적 경로의 `object-fit: contain` 레터박스와 다른 그림이 된다. 가로만 `N × 상자폭` 으로 묶어야 `0%→100%` 스텝이 칸 경계에 정확히 떨어진다. 크로미엄은 세로가 `auto` 면 computed 값을 한 값으로 직렬화한다(실측: 8프레임 → `800%`).
- **실루엣 배율은 피크로 맞춘다.** 개별 프레임이 아니라 프레임 전집합에 맞춰야 한다. 한 프레임에 맞추면 날개를 접은 순간이 기준이 되어 박쥐가 원본의 절반으로 줄어든다. 피크 상대폭 실측: 슬라임 0.651·박쥐 0.906·골렘 0.818 대 원본 0.651·0.906·0.815.
- **죽은 배틀러는 숨을 쉬지 않는다.** `<img>` 티어는 포즈마다 속성을 갈아끼우지 않으므로 사망만 CSS(`.battle-pose-dead`)로 끊는다. 적은 620ms 뒤 `battle-death-fade` 로 사라지지만 파티 몬스터에는 그 페이드가 없어 시체가 계속 호흡했다.
- **스트립 로딩 실패**에는 `data-battler-anim` 을 걷어 정적 `src` 로 돌아간다. 배경만 보이는 구조라 스트립이 404 면 빈 상자가 되기 때문이다.
- **새 배틀러를 붙이는 절차는 `openwiki/battler-idle-playbook.md` 에 있다.** 이 쪽은 런타임 계약·CSS·폴백의 *이유*를 적고, 플레이북은 *만드는 순서*를 적는다. 창 탐색은 눈으로 하지 말고 `scripts/asset-gen/select-battler-idle-window.mjs` 를 쓴다 — 계약 지표는 `scripts/asset-gen/battlerIdleMetrics.mjs` 가 정본이고 테스트와 선택기가 같은 파일을 import 한다.
- **생성기.** 절차 티어는 `scripts/asset-gen/gen-battler-idle-strips.mjs`(Jimp, 상진 60% 만 1px 눌러 발은 고정), 영상 티어는 `scripts/asset-gen/pack-battler-idle-strip.mjs`(키드 프레임 → 정적 원본의 알파 박스에 폭 기준으로 맞춰 셀에 앉힌다). 폭 기준인 이유: 날개짓처럼 상하 진폭이 큰 모션은 전집합 박스가 세로로 길어져, 높이로 맞추면 실루엣 폭이 정적 배틀러보다 명함하게 작아진다(실측: 박쥐 상대폭 0.906 → 0.380).
- 계약 테스트: `test/battlerIdleAnimation.test.ts`(카탈로그 정합·`<img>` 유지·포즈 우선·CSS steps/감속/`!important` 래칫).


- **커스텀 프로퍼티로 길이를 넘길 때 `0` 이 아니라 `0px` 을 써라 — 단위 없는 0 은 `calc()` 를 죽인다(2026-08-30).**
  `_rm2003.css`(현 `_rm2000.css`) 가 `--battle-field-border-width: 0` 을 단위 없이 선언하고 있었다.
  `04-anim-damage-layers.css` 는 그 변수를
  `calc(var(--battle-field-border-width) + var(--battle-stage-inset-top))` 로 소비한다.
  CSS `calc` 는 단위 없는 0 과 길이를 더할 수 없으므로 `calc(0 + 8px)` 는 **invalid** 이고,
  그러면 `.battle-animation-layer` 의 `inset` 선언이 통째로 버려진다. 절대배치 레이어는 남은
  `auto` 로 **0×0 수축**하고, 그 위에서 풀리는 모든 백분율(`--battle-node-x/y`)이 0 이 되어
  이펙트가 무대 좌상단에 쌓인다.
  실측 2026-08-30(출하 `player.html`, 기본 스킨 rm2003(현 rm2000), 1024×768):
  레이어 `computed width 0px height 0px`, 사용된 inset `top 0 right 640 bottom 304 left 0`,
  씬 `grid-template-rows 304px 176px 0px`, 필드 `640×304` — **필드는 정상인데 레이어만 접혔다.**
  이펙트 중심이 대상 스프라이트에서 가로 −0.971 · 세로 −0.911(스프라이트 높이 배수) 벗어났다.
  이것이 "전투 애니메이션 좌표가 이상함" 의 근본 원인이었고, 앵커 계약만 고쳐도 이 수축 때문에
  측정이 실패해 옛 경로로 떨어졌다.
  **왜 `04-anim-damage-layers.css` 의 검증 주석은 이걸 놓쳤나**: 그 주석의 계산 검증은
  vxace(`--battle-field-border-width` = 기본 2px) 기준이었다. 기본 스킨 rm2000 은 그 변수를
  0 으로 덮으므로 검증한 스킨에서만 성립했다. 무대 기하 주석을 고칠 때는 **기본 스킨에서**
  실측하라.
  `--battle-window-skin-width: 0` 은 `border-image-width` 가 소비하는데 그 속성은 단위 없는
  배수를 받으므로 옳다 — 모든 0 에 단위를 붙이라는 규칙이 아니라, **`calc()` 에 길이로 들어가는
  변수**에 한한 규칙이다.
  회귀 가드: `test/runtime/battle-target-anim.spec.ts` 가 `data-animation-anchor-why` 를 읽어
  컨테이닝 블록이 접혔는지 이름 대고 실패한다.
- **전투 애니메이션 앵커는 대상 스프라이트를 실측해서 정한다(2026-08-30).** 산식은 순수 함수
  `battleAnimationAnchor`(`src/player/battleAnimationAnchor.ts`)에 있고, `battleAnimationDom.positionAnimation`
  이 `.battle-animation-layer` 와 대상 스프라이트(`battlerSpriteNode`: `.battle-enemy-image` /
  `.battle-actor-image` / `.battle-actor-sprite`)의 `getBoundingClientRect` 를 넣어 **레이어 박스에 대한
  백분율**을 받는다. 저작 스키마의 `BattleAnimationPosition` 이 세로 위치를 정한다 — `head` = 스프라이트
  상단, `center`(기본) = 세로 중심, `feet` = 접지선, `screen` = 무대 중심. `scope: "screen"` 은 대상을
  무시하고 무대 중심에 놓는다. **px 이 아니라 백분율을 쓰는 이유**: `.battle-scene` 에
  `transform: scale(var(--battle-stage-scale))` 이 걸려 있어 rect 는 배율이 곱해진 시각 px 인데, 같은
  레이어 rect 로 나눈 비율에서는 배율이 약분된다(데미지 팝업이 이미 쓰는 방식과 동일).
  예전에는 대상 노드의 `--battle-node-x/y` 문자열을 그대로 복사했다 — 그 값은 배틀러의 **발**을
  가리키고 `.battle-animation` 이 `translate(-50%, -55%)` 로 12px 만 올려 줬으므로, 144px 급 스프라이트에서
  이펙트가 발목 높이에 찍혔다. 그 백분율 복사는 애니 레이어와 배틀러 그룹의 컨테이닝 블록이 픽셀
  단위로 같아야만 성립했고(과거 실측 72px 어긋남), `position`/`scope` 는 `data-*` 로 찍히기만 했다.
  기준은 **요소의 실제 컨테이닝 블록**(`offsetParent`)의 **패딩 박스**다 — 레이어 엘리먼트를
  그대로 쓰지 않는 이유는 위 0×0 수축 사례이고, 경계 박스가 아니라 패딩 박스인 이유는
  `left`/`top` 백분율이 패딩 박스에서 풀리기 때문이다. **붙인 뒤에 잰다** — 순서가 뒤였을 때
  레이어 박스가 0×0 으로 잡혔다.
  실측 못 하는 환경(레이아웃 없는 happy-dom, 아직 로드 전이라 rect 0×0)에서는 옛 복사 경로가 폴백으로
  남고 `data-animation-anchor="fallback"` 이 찍힌다 — 가드는 이 속성으로 폴백 회귀를 잡는다.
  **남은 간극**: `scope: "allTargets"` 의 N개 동시 재생은 아직 없다. `BattleAnimationSnapshot` 이
  `targetId` 하나만 싣기 때문이며, 좌표 결함이 아니라 별개의 미구현 기능이다.
- **대상 표시는 코너 리티클 + 스프라이트 펄스 두 겹이고, 노드를 감싸는 흰 사각형은 쓰지 않는다(2026-08-30).**
  `06-damage-flash-targeting.css` 의 `.battle-target-selected` / `.battle-targeted` 에 있던
  `outline: 4px solid var(--oprn-battle-window-light)`(#e7f2ff) 를 지웠다. 노드 박스는 스프라이트
  실루엣이 아니고(아군 노드는 `176×192` 고정 그리드 박스), 기본 스킨 rm2000 은 같은 노드에 코너
  리티클(`.battle-target-brackets`)을 이미 그려 조준점이 두 개로 읽혔다. pokemon 스킨은 이미 그 사각형을
  무효화하고 화살표 + 스프라이트 깜빡임으로 갈아탄 상태였으므로, 기본 경로만 옛 표현에 남아 있었던 것이다.
  **선언만 지우면 안 된다 — UA 기본 포커스 링이 그 자리를 메운다.** 흰 사각형 규칙을 지웠을 때
  선택된 적의 계산된 outline 이 `1px auto` 로 남았다(실측 2026-08-30). 즉 옛 규칙은 브라우저
  기본 링을 덮고 있었을 뿐이고, 얇아진 사각형이 그대로 보인다. 그래서
  `.battle-enemy:focus/-visible`, `.battle-actor:focus/-visible` 에 `outline: 0` 을 **명시**한다.
  접근성 판단: 이 전투는 키보드 전용 + 자체 커서 모델이고, 선택 상태는 리티클 + 스프라이트 펄스
  두 겹으로 1px 링보다 강하게 표시되며 `battleFieldDom` 이 `aria-selected` 를 함께 갱신한다.
  커맨드 버튼의 `:focus-visible` 스타일(03/08/13/17)은 건드리지 않는다.
  대체 연출 `@keyframes battle-target-pulse` 는 **노드가 아니라 스프라이트**에 건다 — `.battle-enemy` 의
  `filter` 는 접지 그림자(`07-640-scene-turn-ribbon.css`)가 이미 쓰고 있어 노드에 걸면 그림자가 함께
  깜빡인다. 윤곽 색은 `--oprn-battle-window-light` 토큰을 쓴다(하드코딩 hex 는 CSS 예산 래칫이 잡는다).
  **두 키프레임 모두 `--battle-sprite-filter` 를 먼저 깔아야 한다.** `.battle-enemy-image` 에는
  배경 분리용 `brightness(1.4) contrast(1.5) saturate(1.4)` 가 상시로 걸려 있고
  (01-scene-base.css), CSS 애니메이션은 `filter` 속성을 **대체**하므로 `filter: none` 키프레임이
  0.62초마다 그 보정을 날려 선택된 적만 배경에 묻혔다 깨어나듯 깜빡였다. 중립값
  (`brightness(1) saturate(1)`)으로도 해결되지 않는다 — 기본 사슬 자체를 다시 깔아야 한다.
  `.battle-has-result` 에서는 노드와 스프라이트 **양쪽** 을 꺼야 승리 화면에서 죽은 적이 계속 깜빡이지 않는다.
  하단 대상 메뉴 행은 `08-640-target-panels.css` 의 자기 규칙(금색 그라데이션 + `outline: 0`)이 있어
  아무것도 잃지 않는다.
- 위 두 계약의 증거 경로: 산식은 `test/battleAnimationAnchor.test.ts`(rect 리터럴, 타이밍 없음), 화면은
  `test/runtime/battle-target-anim.spec.ts`(출하 `player.html` 경로에서 계산된 스타일과 비율로 판정 +
  `.omo/evidence/battle-anim-target/*.png`). **편집기 셸을 타는 `test/e2e/` 전투 스펙은 기준선에서도
  `startNewGameFromTitle` 이 런타임 부팅에 실패해 돌지 않는다**(실측 2026-08-30: 손대지 않은
  `oprn-battle-system-targeting.spec.ts` 도 같은 지점에서 실패). `test/e2e/battle-animation-anchor.spec.ts`
  는 계약을 새 앵커 기준으로 갱신해 뒀지만, 그 경로가 되살아날 때까지는 실행 가능한 정본이 아니다.

## 필드 아이템 상태 부여 복구 (2026-09-05)

`playerItemUse.ts`는 `stateEffects`의 `add`를 필드 메뉴에서도 적용한다. 존재하는 상태 중 아직 걸리지 않은 상태만 판정하고, 부분 확률은 저장 가능한 세션 `battle` 난수 스트림을 사용한다. 0%·100%·이미 걸린 상태·삭제된 상태는 난수 스트림을 전진시키지 않는다. 모든 효과가 실패하면 아이템과 충전을 유지하며, 아군 전체 적용은 성공한 대상 수와 관계없이 `transitionItemState`를 한 번만 호출한다. 전투의 저항률 모델은 필드에 적용하지 않는다. `test/playerItemUse.test.ts`가 실제 상태 변경, 소비, 난수 재현, 없는 상태 및 파티 충전을 검증한다.

## Authored combat rules (feature16, 2026-09-21)

- `SkillRecord.damageFormula?` is bounded arithmetic, parsed by `battle/damageFormula.ts` without JavaScript execution. Grammar: decimal numbers, `+ - * / %`, unary signs, parentheses, and the documented `power`, `a.*`, `b.*` variables. Input ≤512 characters, nesting ≤32, intermediate magnitude ≤1e12; nonfinite/divide-by-zero is invalid. Negative final values clamp to zero. A formula replaces base damage **including defense**, then existing element/variance/critical/guard/formation modifiers apply. Malformed imported formulas fall back to the model's legacy formula; the editor refuses invalid edits visibly.
- Optional `criticalRate` 0–100, `criticalMultiplier` 1–10, `cooldownTurns` 0–99, `hitSequence` 1–16 ordered multipliers 0–10 are preserved by normalization and editor mutation. Omission retains legacy behavior. Existing `hitRate` remains 0–100. Damage/healing runs each hit separately and records its timeline; MP/PP is consumed once outside the hit loop. Damage stops after target death; healing can still revive an admitted dead target. A healing skill removing `state_death` admits defeated allies through both UI target selection and direct commands.
- `skillCooldowns` is battle-local mutable/snapshot state, never project or persistent monster state. Casting sets N+1; the casting round's completion decrements to N. N complete subsequent rounds are blocked. Strict round completion and gauge whole-party action-cycle completion each decrement once, including incapacitated rounds. `battleSkillUseFailure` is the shared action/menu/auto check. Enemy Gen1 moves retain unlimited PP but still start authored cooldowns.
- Exact Gen1 retains its accuracy bytes, type/STAB ordering, critical stat choice and pre-action status admission. Optional percent crit overrides its speed-based chance; explicit multiplier replaces doubled-level critical scaling. A formula replaces base only, with default formula critical multiplier 2. Legacy omitted fields preserve the exact existing path. Ordered multipliers apply after model calculation, before formation/resource mutation.
- `predictSkillDamageFor` reports total ordinary-hit sequence damage (variance/crit/miss excluded, as before), stops lethal chains, updates HP/MP between formula hits, and exposes hitChance/criticalChance/cooldownRemaining. Auto combat, enemy authored-skill utility, balance views and `simulateBattle` consume shared runtime/prediction paths. Legacy enemy utility is kept when all new authored rules are omitted.
- Enemy AI conditions: inclusive HP/MP percent ranges (zero max MP counts as 0%), state present/absent, number of living visible teammates excluding self, and session switch equality, plus legacy always/turn. `combatConditionMet` is deterministic and consumes no RNG.
- `EnemyRewards.drops?` replaces the legacy drop only when present; `[]` means no items. Up to 64 rows, each itemId/ratePercent 0–100/quantity 1–99/condition. At victory conditions see the defeated enemy's final state, final living teammates, current battle turn and battle-session switches. Every eligible positive-rate row rolls once in author order; quantities repeat item IDs for existing inventory consumers. No eligible row means no RNG draw. The omitted-array path retains legacy pity logic; capture/hidden exclusions remain.
- Formation helper is owned by `battleFormation.ts` (battle UI feature); combat invokes `formationDamage` once after multipliers and before HP/MP mutation. Snapshot prediction uses the same boundary. Runtime passes party `rows` to actor battler creation.

Supervisor validation (not executed by the implementation agent):
`npm test -- test/feature16CombatSchema.test.ts test/feature16CombatRules.test.ts test/feature16CombatRuntime.test.ts`
Existing focused regression candidates: `test/battleRuntimeSuccessRate.test.ts`, `test/battleStrictRuntime.test.ts`, `test/gen1RuntimeExactIntegration.test.ts`.
## Battle reports and physical formation (2026-09-21)

Completed runtime timelines persist into bounded session reports accessible from Esc → 기록 → 전투 기록. Existing actor rows feed physical-only outgoing/incoming multipliers, with front/legacy unchanged and raw stats preserved. Troop authoring predictions stay in the editor. Exact ownership hooks, UI paths and parent verification: `openwiki/feature16-battle-ui.md`.

## Combat correctness hardening (2026-09-21)

- Strict queued skill actions (including troop-event extra actions) recheck `battleSkillUseFailure` immediately before execution. A newly cooling, silenced or unaffordable queued cast is discarded without MP/PP consumption or another cooldown start. Decrement remains once per completed strict round or gauge action cycle.
- Victory rewards evaluate against the pre-cleanup enemy states. Only afterward are battle-end states removed. `rewardTurn` tracks the actual strict round/gauge cycle containing the action or upkeep; gauge cycle completion must not add another turn when evaluating conditional drops.
- Skill prediction clones vitals, state counters and MP/PP/cooldown maps, consumes one cast cost on the clone, and recomputes every hit against evolving state/vitals. Self targets share the cloned caster. Gen1 enemy unlimited PP is preserved. Ordinary-hit previews apply **guaranteed** state transitions between hits (including RM hit recovery, Gen1 immunity/major-status exclusivity and fire defrost); probabilistic procs remain excluded, just like variance, misses and criticals. No runtime RNG or snapshot data is mutated.
- HP versus MP is retained for both damage and healing in Gen1/RM timeline → sequencer feedback → popup/director text. The HP presentation ledger ignores **all** MP feedback, so MP damage cannot animate HP loss/death. MP gauges continue using authoritative snapshots, as before.
- Parent-only command: `npm test -- test/feature16CombatHardening.test.ts`. Coverage: actual strict extra-cast rejection; gauge cooldown cycles; strict/gauge state/turn drops; cost-aware evolving formula and ordinary-formula predictions; sequencer-to-ledger MP damage; exact Gen1 MP timeline. Implementation agent did not run tests, typecheck, server or browser.

## Gen1 교체 후 이전 적 HUD 잔류 (2026-09-24)

`runtime.visibleEnemies()`는 Gen1의 현재 적 한 마리만 반환한다. 필드 갱신은 새 노드를
추가하면서 이전 노드를 제거하지 않아, 첫 상대를 쓰러뜨린 뒤 다음 명령 화면에 이전
몬스터와 HP 띠가 남았다. `syncEnemyGroup`과 별도 HP 목록의 `syncEnemyListPanel`은 전달받은 snapshot의 배틀러 ID에 없는
노드를 정리한다. `battleDom.syncView`의 `retainDepartedEnemies: sequenceBusy`로
진행 중 타격·포획 연출의 대상은 유지하고, 시퀀스 종료 후 정리한다. 생존 여부만으로
삭제하면 RM 전투의 쓰러짐 연출과 현재 snapshot의 사망 적까지 지우므로 그렇게 하지 않는다.
회귀 계약은 `test/battleEnemyRosterDom.test.ts`이며 이번 세션에서는 vitest를 실행하지 않았다.

## 트레이너 전투의 도입 문구 (2026-09-24)

`introDirectorState`는 snapshot.troopId의 `trainerBattle`을 먼저 확인한다. 명시된 트레이너 팀은
팀 이름으로 「승부를 걸어왔다!」를 표시하며, 그렇지 않은 팀만 기존 종족 기반 야생 판정을 따른다.
적 이름에 소유자 이름이 있다는 이유만으로 트레이너라고 추정하지 않는다. 포획 차단 조건은 그대로다.
새솔 라이벌 실전에서 몬스터 종족만 보고 「야생의 세린의 …」로 소개하던 불일치를 확인했다.

### 야생 도입 문구의 이름 출처와 「야생」 접두 (2026-10-23)

「야생의 ○○이 나타났다!」의 ○○는 **트룹 이름이 아니라 살아 있는 적 배틀러의 이름**이다
(`enemyBattlers` 가 `normalizeEnemyRecord(...).name` 을 싣고 `introDirectorState` 가 그것을 쓴다).
그래서 저자가 적 이름에 영문 id 를 넣으면 화면에 그대로 나온다 — 새솔 RED 예제는
`enemy_sr_wild_chickadee` 이름이 「야생 chickadee」 였다(수정: 종 이름 치카디·퍼즐·하울러,
트룹 이름 「야생의 치카디」). 「야생의」는 이 문장이 소유하므로, 적 이름이 이미
「야생 」/「야생의 」로 시작하면 인트로에서만 그 접두를 떼어 낸다(`monsterCollection.stripWildNamePrefix`;
뒤에 공백이 올 때만 — 「야생화 꿀」은 그대로). 같은 접두를 붙이는 3세대 호칭
`emeraldBattlerName`(「야생 ○○」·「상대 ○○」)도 같은 함수로 뗀다 — 프리셋 생성기
`playableSegment.ts` 가 적 이름을 「야생 슬라임」으로 저작하고 monster-collect 팩은
`oprnMonsterStyle: emerald` 이므로, 이 처리가 없으면 생성된 게임의 첫 조우가
「야생의 야생 슬라임이 나타났다!」·행동 줄이 「야생 야생 슬라임」 으로 읽혔다.
회귀: `npm run qa:runtime -- --scenario rt-saesol-wild-troop-english-name --checkpoint-set rt-saesol-wild-troop-english-name --checkpoint all`.

### Emerald trainer portraits (2026-10-04)

`introDirectorState` marks only the first trainer sentence with the local
`trainerIntroduction` presentation flag. The following `sendOutDirectorState`
still uses `step: intro`, without that flag; no project/save schema is added.
`battleDom` mounts `emeraldTrainerIntro` only on the authored Emerald surface
outside on-field battles, using the existing audio context's live play session.
`mx_troop_${event.id}` identifies the event in the current map. The active page
is selected with live session conditions and battle switches/variables/self
switches, rather than assuming page zero or reading the editor start session.

Uploaded `oprn_emerald_field_cast_1` / `_2` graphics are supported, plus the start-theme
sheets `oprn_emerald_field_cast_<desert|snow|coast>` (slots 0·1 residents → `resident` pose,
slot 2 trainer → `explorer` pose; 2026-10-07 — themed walkers have no battle picture of their own yet). For a
finite integer pattern in 0..95, character index is
`floor(floor(pattern/12)/4)*4 + floor((pattern%12)/3)`. Slots map to hero, rival,
professor, nurse, merchant, mother, resident, gym_leader, company_agent, captain,
worker, explorer, student, ranger, moon_leader, hiker. The pair requires uploaded
picture IDs `oprn_emerald_trainer_<role>` and `oprn_emerald_trainer_hero_back`,
with width64/height64 metadata for native Emerald poses and resolvable URLs.
Explicit older height96 pictures remain a separate `legacy-tall` compatibility
profile. Each picture's actual decoded width/height must exactly match its
accepted metadata; unknown dimensions, metadata/decode mismatch and broken URLs
retain the native battle fallback. The pair can mix the two supported profiles.
There is no placeholder art, implicit resizing or custom-sheet inference.

**Trainer picture sizes (2026-10-15 generalization).** `src/player/trainerPictureSize.ts` is the single contract shared by
`emeraldTrainerIntro` and the export collector (`webExportAssets`): widths 64 or 128, height equal to width or 1.5x
(64x64, 64x96, 128x128, 128x192). The on-screen width is always 128px, so the display scale is `128 / width`
(64 wide at 2x, 128 wide at 1x; exposed as `data-portrait-scale`, profile `hires-square` for 128x128). Field anchors,
the 240px battle field and the platform positions are unchanged, so existing 64x64 / 64x96 pictures render exactly as
before. Throw sheets: each frame is square (64 or 128), 2-8 frames, always shown as one 128x128 box. Bundled
(`/assets/battle-trainers/<role>/...`) pictures are sized after decode instead of assuming 64x64.
`scripts/qa/runtime/emerald-trainer-dimensions.mjs` covers the new sizes and throw sheets.

The separate `emeraldTrainerIntro.css` renders native64×64 portraits at128×128 and
legacy64×96 portraits at128×192, exact integer2× in both dimensions with
`object-fit:contain`. Width/height attributes and CSS height agree with each
picture's metadata. Bottom anchors remain240px for the hero and210px for the
opponent in the240px battle field. A short32px stepped entrance is disabled for
reduced motion. Only after both
images load does its root marker hide native monster groups and HP cards.
Missing/corrupt pictures retain the native scene. Send-out immediately removes
that marker; roster nodes are never replaced. Destruction removes the portrait
layer and handlers, and late loads cannot revive a removed introduction.
Focused native source-player evidence:
`/tmp/oprn-emerald-20261004/trainer-intro-source/SUMMARY.md` (missing-art and
custom-sheet fallback, first/sending-out distinction, repeated destroy). Real
generated portrait appearance requires standalone QA after asset registration.

The original [Emerald trainer front picture](https://github.com/pret/pokeemerald/blob/master/graphics/trainers/front_pics/brendan.png)
is64×64; the [back picture](https://github.com/pret/pokeemerald/blob/master/graphics/trainers/back_pics/brendan.png)
is a64×256 vertical strip of four64×64 poses. The current intro supports one
static pose resource, not that full back strip. Send-out still removes trainer
portraits and reveals native monster battlers; this dimension correction does
not add back-pose/send-out animation.

Focused renderer/CSS fixture gate:
`node scripts/qa/runtime/emerald-trainer-dimensions.mjs /tmp/trainer-dimensions`.
It verifies native, legacy and mixed profiles at uniform2×, bottom anchors,
send-out visibility, rejected dimensions/full strips, decoded mismatch, broken
images and late-load destruction. Read `SUMMARY.md` first. Its synthetic PNGs
and fixture URL resolver prove geometry/fallback mechanics only; final generated
art, canonical load and shipping battle playback require separate evidence.

## 포획 불가 전투의 가방 목록 (2026-09-25)

`battleCommandDom.captureItems`는 `snapshot.troopId`의 `trainerBattle` 또는
`uncapturable`이 true이면 빈 목록을 반환한다. 몬스터식 가방과 일반 포획 하위 메뉴,
가방 수량 표시가 동일 정책을 쓴다. 회복 아이템은 유지하고 야생전의 볼은 그대로 표시한다.
엔진 `runtime.ts`의 포획 거부 검사는 계속 필요하다. UI 필터는 엔진 검증을 대체하지 않는다.
새솔 약품 회수 트레이너전에서 포획 버튼이 가방에 나타난 것을 전용 플레이어로 재현했다.
회귀 정의: `test/gen1BattleCommandDom.test.ts`의 두 제한 유형과 기존 야생전 경로.
이번 세션에서는 Vitest를 실행하지 않았다.


## 특수 명령 · 입력 기술 · 다부위 적 (명작 공백 #4 #8 #10, 2026-09-27)

- **특수 효과** `SkillEffect` 에 네 종류가 더해졌다(`src/battle/battleSpecialEffects.ts`):
  `steal`(대상 `EnemyRecord.stealItems [{itemId,rate}]` 를 차례로 굴려 하나를 빼앗는다, 적마다 1회) ·
  `scan`(라이브라 — HP/MP·약점을 전투 메시지로 알리고 `BattleBattlerSnapshot.scanned` 로 HP 바를 드러낸다) ·
  `learnEnemySkill`(청마법 — 대상의 `SkillRecord.learnable` 기술 중 모르는 것 하나를 배운다. 그 기술을 아는 배우는 learnable 기술에 맞아도 배운다) ·
  `randomSkillFrom {skillIds}`(흉내·춤·슬롯).
- **입력 커맨드** `SkillRecord.inputSequence {keys, timeLimitMs, successMultiplier?, failMultiplier?}` — 전투 UI 가 키를 순서대로 요구하고(`battleInputSequence.ts`, `24-input-prompt.css`)
  시간 안에 맞히면 성공 배율, 틀리거나 늦으면 실패 배율을 위력에 곱한다. 자동 전투·적은 입력 없이 기본 위력이다.
- **홀드 차지(액션 전투)** `ActionSkillProfile.chargeTiers [{holdMs,multiplier}]` — 캐스트 키를 누른 시간이 넘은 가장 높은 단계의 배율. 생략하면 즉시 발동(기존).
- **다부위 적** `TroopMemberRecord.partOf`(본체 인덱스)·`partTag`. 본체가 쓰러지면 부위도 쓰러지고, 부위가 파괴되면 본체 행동 중 `requiresPart` 가 같은 것은 쓰지 않는다.
  **부위 손실 상태** `StateRecord.disablesEquipSlot` — 그 상태인 동안 해당 장비 슬롯의 능력치 보너스를 잃는다(F&H 팔 절단).
- 테스트: `test/mgL4SpecialCommands.test.ts`, `mgL4InputCharge`, `mgL4MultiPartEnemies`.

## 롤링 HP · 움직이는 배경 · 화면 색 필터 (명작 공백 #15 #37, 2026-09-27)

- **롤링 HP** `system.battleRollingHp`(+ `battleRollingHpPerSecond`, 기본 40) — 규칙 엔진은 피해를 즉시 확정하고 `src/player/rollingHp.ts` 가 **표시와 결산만** 바꾼다.
  표시 HP 가 실제 HP 쪽으로 흘러가고, 실제 0 인데 미터가 남은 아군은 「쓰러지는 중」이다. 결과 화면이 뜨는 순간 미터를 멈추고 승리·도주면 남은 HP 로 살아남는다. 패배는 결산하지 않는다.
- **움직이는 전투 배경** `TroopRecord.backdropAnimation {scrollX, scrollY, waveAmplitude, waveFrequency, paletteCycleSeconds}`(0/생략 = 끔, 범위는 `project/battleBackdropAnimation.ts`).
  `player/battleBackdropMotion.ts` 가 그린다. `prefers-reduced-motion` 이면 정지 배경.
- **화면 색 필터** Tint Screen(m2-046)에 `saturation 0~200 · grayscale 0~100 · sepia 0~100`(`project/eventCommands/screenFilter.ts`). 필드는 `.play-stage` 오버레이 backdrop-filter, 전투는 `.battle-field` filter.
  필드가 없는 옛 명령은 중립값(100/0/0)이라 예전과 같다. 세이브에 들어간다.
- 테스트: `test/mgL5bvisRollingHp.test.ts`, `mgL5bvisBackdropMotion`, `mgL5bvisScreenFilter`.

## 전투 개시 형태 · 동료 작전 · 패배 규칙 · 피해 전가 · 도주 가산 (명작 공백 #3 #11 #20 #33 #34 #36, 2026-09-27)

모두 옵트인이다. 필드가 없는 옛 프로젝트의 전투 결과는 바뀌지 않는다.

- **개시 형태(#3)** — `BattleStartFormation` = normal / preemptive / backAttack / pincer / surprise(`src/battle/battleFormation.ts`).
  `battleProcessing.formation`으로 지정하거나, `system.battleFormationRoll`이 켜져 있으면 파티·적 민첩과 심볼 접촉 방향으로 굴린다. 끄면 항상 보통이다.
  선제는 적 게이지가 0에서 출발하고, 백어택·협공은 아군 대열을 뒤집고 방어가 약해진다.
- **동료 작전(#11)** — `ActorOptions.autoBattle`(배우 또는 직업)이면 명령 메뉴 없이 스스로 행동하고, `autoTactic`으로 성향을 고른다:
  attackAll / healFirst(HP 70% 아래 회복) / conserveMp(MP 0 기술만) / followOrders. 생략하면 기존 균형 AI다.
- **패배 규칙(#20)** — `StateRuntimeEffects.incapacitates`(석화처럼): 이 상태는 행동하지 않고, 아군 전원이 쓰러졌거나 이 상태면 패배다. 스캔은 `SkillEffect scan`(아래 #10 절).
- **피해 전가(#33)** — `StateRuntimeEffects.damageToMpRate`: 받는 HP 피해의 이 비율을 MP로 먼저 갚는다(MP가 모자라면 나머지는 HP로).
- **도주 가산(#34)** — `system.escapeBonusPercent`: 도주에 실패할 때마다 다음 확률에 %p를 더한다. **생략 = 0(가산 없음, 예전 식 그대로)**.
  스냅샷의 `failedEscapeAttempts`가 전투 중 누적 횟수다.
- **최후의 일격(#36)** — `EnemyReaction.trigger: "onDeath"`: 아군 타격으로 쓰러진 적이 전투당 한 번 `skillId`를 쓰고 쓰러진다. 아군이 전멸했으면 패배가 우선한다.

검증: `test/mgL2Bflow{Formation,Tactics,Defeat,DamageToMp,Escape}.test.ts`, 화면은 `scripts/qa/runtime/masterpiece-battle.scenario.mjs`(선제 배너).

## 리미트 · 기력 · 파티 게이지 · 감정 상성 · 장비 부여 (명작 공백 #7 #9 #16 #21 #23, 2026-09-27)

- **리미트(#9)** — `system.limitGauge { enabled, label?, takenRate?, dealtGain? }`: 받은 피해의 최대 HP 대비 비율(×takenRate%)과 명중마다 dealtGain으로 찬다.
  `SkillRecord.limitSkill`은 게이지가 가득일 때만 쓸 수 있고, 쓰면 비운다.
- **두 번째 자원(#21)** — `system.resource2`(TP식, 피해로 찬다) + `SkillRecord.resource2Cost`.
- **파티 게이지(#16)** — `system.partyGauge`(OMORI Energy식 공용 게이지) + `SkillRecord.partyGaugeCost`(추격 연계기).
  세 게이지 모두 `battleGaugeHud`가 전투 HUD에 그린다(`data-testid` `battle-limit-*` / `battle-resource2-*` / `battle-party-gauge`).
- **감정 상성(#23)** — `StateRecord.emotion { family, tier }`: 같은 family를 다시 걸면 tier가 오른다. `system.emotionCycle [{attackerFamily, targetFamily, multiplier}]`이 피해 배율이다.
- **장비 부여(#7)** — `EquipmentRecord.grantsSkillIds` / `grantsCommand`: 장착 중에만 스킬·명령이 전투 메뉴와 자동 전투에 뜬다.
  `effectFlags.halfMpCost`를 MP 계산이 실제로 소비하고, `ItemUpgradeRule.target: "equipment"`는 끼운 장비를 그 자리에서 강화한다.

검증: `test/mgL3{BattleGauges,BattleGaugeHud,BattleEmotion,BattleResourceEditor,EquipmentGrants}.test.ts`, 화면은 `masterpiece-battle`(게이지 비트).

## 공용 몬스터 옛 그림 폐기 (2026-10-02)

[현재 공용 140종 · 343장 폐기 · ID 호환성 · 실제 RM2003 스킬 비교](native-enemy-retirement.md). 새 자산을 카탈로그와 초상 생성기 양쪽에 등록하고, 퇴역한 폴백/영상 idle을 되살리지 않는다.

### 공용 이동 설계·32종 전투 기믹 (2026-10-02)

기존 도트 연출 레코드에 `movement`, 스킬에 `battleGimmick`을 추가했다. 미리보기·실전의 순수 이동 계산,
배우별 경로, 전투 장부와 조건 분기, 공용 기본 데이터와 편집/조수 저작은 [battle-motion-programs.md](battle-motion-programs.md)를 따른다.

## Emerald authored monster profile

See [Emerald runtime surfaces](emerald-runtime-surfaces.md). `meta.oprnMonsterStyle.reference=emerald` uses its own480×320 surface binder and scoped pale status/message/text-command geometry. Existing640×480 scaling, normal Pokemon fan skin, battler animation ownership and Gen1 mechanics retain their contracts.

## Monster result EXP gauge (2026-10-04)

`BattleSnapshot.eventState.monsterCollection.instances` is an optional read-only
projection of the battle's original `partyMonsters` EXP/level/species/instance
IDs. `runtime.snapshot()` publishes only those four fields for the at-most-six
battle party; it does not copy the box, graphics or nested move data. These are
pre-reward values for presentation and are never a reward write-back source.

`battleDirectorDom.expGaugeProgress()` uses `monsterInstanceId` to select that
instance, its authored species EXP curve (or `DEFAULT_MONSTER_EXP_CURVE`), and
`participatingActorIds` to preview the same collected EXP the monster reward
path awards. The gauge animates within the current level interval, reaching
100% when the existing level-up preview crosses the next threshold. It does not
modify instances or award EXP. The ordinary actor branch still uses its existing
actor EXP curve and `expForRewardActor` policy. Missing monster snapshots remain
an empty gauge rather than reading editor start-state or guessing XP from Lv.


### Emerald trainer source dimensions correction (2026-10-04)

Owned64×64 trainer fronts and waist-up player back are rendered at exact2× (128×128) using the existing bottom platform anchors. Explicit legacy64×96 custom portraits remain supported as128×192; that transport is not Emerald native. The native image dimensions are validated after decode as well as authored metadata. Original rawtrainer paintings are normalized by the reviewed portrait lifecycle; source art and pixels are not painted by the converter. Standalone game QA verifies actual trainer visibility, handoff, Continue and victory; colored-rectangle dimension fixtures are separate layout checks.

Native trainer assets must also survive `webExportAssets.collectProjectStrings`: implicit owned trainer pictures accept64×64 and explicitly authored legacy64×96, matching the renderer. The former96-only collector silently pruned all17native pictures while leaving a functioning monster-battle fallback. `emerald-native-dependencies.mjs` guards the actual collector against this regression, and `emerald-native-battle.mjs` verifies the actual compiled export with a genuine previous Continue slot, native trainer handoff, victory reward and level-up. Private party/teleport preparation is recorded; it does not claim a natural whole-campaign playthrough.

### 경험치 바닥 — 시작 레벨 > 1·중간 합류 (2026-10-21)

- 새 게임의 `session.actorExperience` 는 시작 파티를 0 으로 채우고, 중간에 합류한 동료는 값이 없다. 그런데 레벨 업은
  배우 곡선의 누적 문턱(`totalExpForLevel(actor.expCurve, level+1)`)과 비교하므로, `initialLevel` 이 6 인 파티는 보스를 잡아도
  0+보상이 Lv7 문턱에 못 미쳐 레벨이 오르지 않았고 결과 창은 「다음 Lv까지」를 엉뚱하게 셌다(폴른 스타 가혹 검수).
- 이제 `battleRewardsToSession` 은 적립 전에 현재 레벨의 바닥(`totalExpForLevel(normalizeActorRecord(record).expCurve, level)`)까지 올린 뒤
  보상을 더하고, 결과 파티 카드(`battleDirectorDom.resultPartyCard`)도 같은 바닥에서 센다. 레벨 1 로 시작하는 게임은 바닥이 0 이라 그대로다.

### 도망 불가 안내와 경험치 분배 expSplitAlive (2026-10-16)

- `canEscape:false`(트레이너 전 `place_trainer` 기본·이벤트가 막은 전투)에서 「도망간다」 줄은 회색(`aria-disabled`)이지만 이유를 말하지 않았다.
  이제 그 줄에서 확인키를 누르면 문장 창이 이유를 말한다(`emeraldNoEscapeLine`: 트레이너 전은 「안돼! 승부 중에는 도망칠 수 없어!」, 그 밖은 「도망칠 수 없다!」).
  `BattleDirectorState.flash` 가 붙은 이 안내는 커서를 옮기면 원래 「○○는 무엇을 할까?」로 돌아오고, 그 사이 다시 그려져도 덮이지 않는다(`shouldRefreshCommandPrompt`).
  행동은 막힌 채 그대로다(런타임 `escape` 적법성은 바꾸지 않았다).
- `system.rewardPolicy.expSplitAlive`(조수: `configure_game_systems rewardPolicy {expSplitAlive:true}`) — 3세대식 분배.
  끄면(생략) 참전자 전원이 전액을 받고 **쓰러진 참전자도 받는다**(예전부터의 동작; 결과 문장은 쓰러진 줄을 빼고 말해 서로 달랐다).
  켜면 참전해 쓰러지지 않은 몬스터만 총량을 그 수로 나눠 받는다(총량이 있으면 몫 최소 1). `battle/rewardPolicy.monsterExpPlan` 이 런타임 레벨업 미리보기·
  세션 적립(`battleRewardsToSession`)·결과 문장(`snapshot.rewards.monsterExp`)의 단일 기준이다. `expShare`(벤치 절반)는 분배 몫의 절반으로 이어진다.
  결과 문장은 교체로 대기에 물러난 참전자(`reserveActors`)도 한 줄씩 말한다.

### 못 움직인 차례·얼음 녹음·명령 대사의 결과 찾기 (2026-10-07)

- 명령 대사(`actorCommandDirectorState`)는 이 액터의 결과 엔트리를 붙인다. 명령한 상대가 이미 쓰러져 런타임이 다음 상대로 돌렸으면
  이 액터의 첫 결과를 쓰고, 못 찾으면 `lastActionResult` 는 **이 액터 것일 때만** 빌린다. 예전에는 상대의 마지막 타격을 빌려
  「새싹토의 새싹치기! / 효과가 굉장했다!」(풀→얼음)로 읽혔다.
- strict 라운드는 명령을 모아 둔 뒤 속도 순으로 실행한다. 그 사이 단일 대상이 쓰러지면 그 공격·기술·적 통상 공격은
  같은 명단의 다음 생존자에게 간다(`nextLivingBattler`). 명단에 없는 id 는 돌리지 않는다. 아군 회복은 가장 다친 생존 동료 규칙을 유지한다.
- 액터의 첫 엔트리가 `incapacitated` 이면 명령 대사를 붙이지 않는다(`battleSequencer` `commandIncapacitated`).
  에메랄드 문장은 `emeraldMajorStatusLine`: 얼어 버렸다 / 얼어붙어서 움직일 수 없다 / 얼음이 녹았다, 잠·마비·독·화상.
- 1세대 얼음은 기본적으로 치료 전까지 못 움직인다. 상태 레코드의 `recoverNaturallyChance` 가 있으면 행동 전 그 %로 녹는다
  (`Gen1StateRecordRef.thawChance`, 녹으면 `stateRemoved` 뒤 그 차례에 행동). 에메랄드 프로필(`configureEmeraldMonsterStyle`)이 20 을 넣는다 —
  55% 얼리기 기술 하나에 1관에서 전멸했다. 녹음 굴림이 전투 난수를 한 바이트 쓰므로 그 뒤 전투 결과가 달라진다.
- 헤드리스 몬스터 전술(`sceneTestRunner` `actHeadless`)은 리더 체력이 60% 아래이고 다음 한 방(예상 ×1.5 + 화상·독 한 틱)에 쓰러질 수 있으면
  자기 회복 기술을 먼저 쓴다 — 챔피언 앞에서 명중 90% 기술이 빗나가고 급소·화상에 반 체력으로 쓰러져 열 번 연속 졌다.

### 레벨업 기술 배우기·잊기 장면 (2026-10-16)

- 몬스터는 기술을 4개(`MONSTER_SKILL_MAX`)까지 안다. 레벨업 습득 기술이 칸에 안 들어가면 `pendingSkillIds` 로 보류된다(`applyLearnedMonsterSkills`).
  이전에는 이 보류 기술에도 결과 문장이 「○○는 △△를 배웠다!」라고 말해서 거짓이었고, 고르는 곳은 메뉴(`playerStatusMenuDetails`)뿐이었다.
- `MonsterLevelUpPreview.overflowSkillIds`(`previewMonsterExperience`, `splitLearnedMonsterSkills` 와 같은 순서·기준)가 칸이 모자란 기술만 가린다.
  비면 필드가 없다. 에메랄드 결과 문장(`emeraldResultRows`)은 이 기술을 「배웠다!」에서 뺀다.
- 에메랄드 몬스터 스타일의 승리 뒤 `playSceneBattle.onResult` 가 진화 장면보다 먼저 `emeraldMoveLearnScene.playEmeraldMoveLearns` 를 연다:
  「○○는 △△를 배우고 싶어 한다! 하지만 기술이 4개라 더 배울 수 없다!」 → 예/아니오 → 네 기술 목록 → 「A를 잊고 △△를 배웠다!」.
  X/Esc 는 한 단계 뒤로, 아니오 = 「배우기를 미뤘다」(보류로 남아 메뉴의 몬스터 화면에서 다시 정한다 — 데이터를 잃지 않는다).
  `unforgettable` 기술은 줄이 흐리고 고르면 거절 문장. 장면은 결정만 돌려주고, 세션 반영은 `applyBattleRewardsToSession` 뒤에
  `replacePendingMonsterSkill` 로 한다(취소·중단이면 미룸). 다른 전투 스킨은 이전 그대로 메뉴 경로다.
- 증거 장면: `scripts/qa/runtime/poke-battle-sys.probe.mjs learnForget`(원 해상도 960×640, `verify-shots/poke-sys-battle/pa*.png`).

### 기술 규칙 어휘: 고정 피해·연속 타수·반동·풀죽음 (2026-10-16)

모두 `SkillRecord` 의 선택 필드다 — 없으면 기존 기술·기존 저장 바이트·난수열이 그대로다(`normalizeSkillRecord` 가 있을 때만 키를 쓴다).
어휘·정규화·굴림은 `src/project/skillBattleRules.ts` 한 곳.

- `fixedDamage {mode:"level"} | {mode:"amount",amount}` — 피해 식·급소·날씨 대신 정해진 양(지구던지기·용의분노). 명중 굴림과 타입 무효(상성 0 배 → 0)는 그대로.
  **gen1 전투 모델만** 먹는다(`applyExactGen1Damage` 의 `fixedDamage`). 보통 기술과 같은 난수 바이트를 쓰므로 난수열 이동이 없다.
- `multiHit {min,max}` (2~5) — 한 번 쓰면 무작위 타수(2~5 는 2·3 번 각 3/8, 4·5 번 각 1/8). `hitSequence` 가 있으면 그쪽이 이긴다. 규칙이 없으면 rng 를 쓰지 않는다.
  대상이 쓰러지면 멈추고(`applySkillCast` 의 기존 break), 실제로 맞은 횟수를 `recordSpecial` 로 「N번 맞았다!」.
- `recoilPercent` — 준 피해(타마다)의 N%, 최소 1 을 시전자가 입는다. 타임라인 `aside:"recoil"` damage 엔트리(시전자 자신 대상)라 HP 바가 줄고 연출 대상·타수로 세지 않는다(`retroSkillChoreography.isAside`).
  gen1·비 gen1 둘 다 먹는다(`applySkillRecoilAndFlinch`).
- `flinchChance` — 피해를 준 명중 뒤 확률(gen1 은 `gen1EffectChanceSucceeds`)로 대상이 **이번 라운드 자기 차례를 잃는다**. 대상이 이 라운드 큐에 아직 남아 있을 때만(`actsLaterThisRound`) 굴리므로 느린 시전자가 쓰면 아무 일도 없다 — 선공(`movePriority`)과 짝.
  `flinchedBattlerIds` 는 라운드 끝(`completeStrictRound`)에 비우고 저장하지 않는다. 차례 때 `prepareGen1CombatAction` 이 `incapacitated{flinch:true}` 엔트리를 남기고 행동을 막는다(문장은 상태 이상 문장이 아니라 「…는 풀이 죽어 움직일 수 없다!」, `battleSequencer`).
- 조수: `upsert_skill` 의 네 필드(`dbTools` 스키마 + `validateSkillBattleRules` 가 틀린 모양을 허용 값과 함께 거부). `toolCapabilityIndex` `monster-battle-depth` 정책에 어휘·쓰는 법·「상태로 흉내 내지 말 것」 추가.
  자료집 기술 편집(`databaseCombatRuleFields`)에도 칸이 있다(고급 칸 접힘은 값이 있으면 열린다).
- 한계: 고정 피해는 gen1 만. 적(야생·트레이너)도 같은 기술을 쓰면 같은 규칙을 탄다. 비 strict 흐름에서는 풀죽음이 라운드 개념이 없어 먹지 않는다(`strictResolution` 없음).
- 시각 QA: `scripts/qa/runtime/poke-battle-sys-d.probe.mjs`(player.html, 장면 fixedDamage·multiHit·recoil·flinch). 테스트 `test/skillBattleRules.test.ts` 는 작성만 했고 미실행.

### 더블 배틀(2대2) 설계 메모 — 구현하지 않았다 (2026-10-16)

**지금 상태(실측, `activeSlots` 2 로 강제한 에메랄드 트레이너 전 캡처 `verify-shots/poke-sys-battle/ad1-double-attempt.png`).**
- 일반 RPG 모델(`battleModel` 비 gen1)은 이미 여러 명이 동시에 싸운다 — `activeSlots`(`TroopRecord.activeSlots` > `system.activeSlots` > 파티 수, `battleFormation.ts`)만큼 `activeActorIds` 가 차고 적도 `visibleEnemies()` 가 여럿이다. 대상 선택(`targetSelection`·`battleTargetResolver.ts`)과 범위 기술(`scope: allEnemies/allAllies`)도 있다.
- **에메랄드·포켓몬 경로는 구조적으로 1대1이다.** `singleFileEnemies = gen1 || (pokemon 스킨 && troop.activeSlots<=1 && 적 여럿 && 전부 종 있음)` 이라 `battleModel==="gen1"` 이면 적은 항상 한 마리씩만 나온다(`visibleEnemies()`·`promoteNextGen1Enemy`·`gen1EnemyOrderIds`).
  `formationActiveSlots` 도 gen1 에서 기본 1. 그래서 `activeSlots: 2` 만 올리면 아군 HUD 가 두 칸으로 쌓이지만(캡처 하단 두 상자) 적은 한 칸이고, 두 번째 적·대상 고르기는 없다.
- 에메랄드 HUD(`emeraldSurfaces.css` 의 `.battle-enemy-list-row`/`.battle-party .battle-actor-status`)는 상자 하나를 전제로 위치를 잡는다 — 둘이면 아군 상자가 서로 겹쳐 오른쪽 아래에서 위로 밀려 오른다.

**원작이 하는 일(더블 배틀 규칙).** 아군 2·적 2가 동시에 서고, 매 라운드 각자 기술/교체/가방을 고른다. 단일 대상 기술은 대상(적 둘·아군 하나)을 고르고, 범위 기술(`allEnemies`)은 모두 맞는다(여럿 맞으면 피해 0.75 배). 한쪽이 쓰러지면 대기 몬스터가 그 칸에 들어온다. 경험치는 참전한 모두가 나눈다.

**구현 단계 제안(작은 PR 여러 개, 각각 옵트인 = `activeSlots>=2` 인 트룹만).**
1. **런타임 1대1 가정 풀기.** `singleFileEnemies` 를 「트룹이 `activeSlots>=2` 면 끈다」로 좁히고, `visibleEnemies()` 가 최대 `activeSlots` 마리를 돌려주게 한다. 뒤 대기 적은 `gen1EnemyOrderIds` 순서로 쓰러진 칸에 채운다(`promoteNextGen1Enemy` 를 칸 단위로).
   `formationActiveSlots` 가 gen1+pokemon 스킨에서도 `system.activeSlots` 를 따르게 한다. 단일 대전 트룹(`activeSlots<=1`)의 기존 경로는 그대로 — 바이트·난수열 불변이 조건.
2. **대상 고르기.** 단일 대상 기술은 `targetSelection`(이미 있음)을 에메랄드 화면에서 열어 적 둘 중 하나를 고른다(좌우 키, 선택된 적 HUD 에 커서). 적의 단일 대상 기술은 아군 둘 중 하나를 `chooseBasicEnemyTarget`/`refreshedEnemyTargetId` 로 정한다(이미 있음).
3. **범위 기술 감쇠.** `scope: allEnemies/allAllies` 로 여럿이 맞으면 피해 ×0.75 — `SkillRecord` 에 규칙 필드를 새로 만들지 말고 `rewardPolicy` 옆 `system.doubleBattle {spreadPenalty?: number}` 한 곳에 둔다(없으면 기존 감쇠 없음).
4. **교체·쓰러짐.** 칸 하나가 쓰러지면 그 칸만 `forceSwitch`(이미 있는 강제 교체 선택창을 칸 번호로 열기). 라운드 안 순서는 `strictRoundActions` 가 이미 모든 행동을 속도·우선도로 정렬하므로 칸 수만큼 행동이 늘기만 한다(풀죽음 `flinchedBattlerIds` 도 칸 기준으로 그대로 동작).
5. **경험치.** `participatingActorIds` 가 이미 참전자 집합 — `monsterExpPlan`(옵트인 `expSplitAlive`)과 그대로 맞물린다.
6. **화면.** 에메랄드 HUD 를 두 칸 레이아웃으로: 적 상자 둘 위 좌측 세로, 아군 상자 둘 아래 우측 세로, 몬스터 그림 앵커(`battleEnemyFit.ts`·`battleAnimationAnchor.ts`)를 두 자리 좌표로. 이 단계가 가장 크다 — 새 도트 그림은 필요 없지만 앵커·겹침 검수에 원본 해상도 캡처 루프가 필요하다.
7. **조수.** `place_trainer` 에 `double: true`(적 2마리 이상 + `activeSlots: 2`)를 추가하고 `toolCapabilityIndex` 의 monster-field-rules 정책에 한 줄. 도구가 만들지 못하는 더블 트룹은 쓰지 않는다.

**막는 것(하지 않은 이유).** 6번 화면 작업이 에메랄드 HUD·앵커·진행 비트(`battleSequencer`)를 동시에 건드려 한 PR 로 안전하게 검증할 수 없다. 이번 범위는 어휘·규칙 PR 을 먼저 끝내는 것이어서 메모로만 남긴다.

## 기술 목록 폭 — 룩 프리셋(actor·keys·fan)

retro2003 sideview 의 명령 창은 `data-look-command`(actor 156px · keys 152px · fan 210px)에서 `_battle-look.css` 가 절대 배치와 고정 폭을 잡는다. 이 폭은 루트 명령 4~5개용이라 기술·아이템 목록(`.battle-submenu-header` 가 있는 메뉴)에서는 한글 두 자 이름도 「마…」 로 잘렸다(jrpg-loop-2 ct1 실측, #2773 의 `grid-column` 규칙은 이 절대 배치 앞에서 무력했다). 목록이 열린 동안만 `left:150px; width:296px` 로 왼쪽으로 넓힌다(오른쪽 끝은 그대로). 프리셋별 위치는 건드리지 않는다.

## 스냅샷 소유권·전술 전투 수명 (#2586, 2026-10-22)

- **`runtime.snapshot()` 은 호출 시점의 값이다.** 런타임이 계속 고치는 컨테이너 — `roundLogs`·`eventLogs`·`capturedMonsters`
  (배열 사본), `rewards`(`structuredClone`), `eventState.switches`·`variables`·`inventory`(객체 사본, `battleEvents.snapshot`) — 는
  복사해서 넘긴다. 예전에는 같은 객체를 넘겨, 전투 시작 때 받은 스냅샷이 승리 뒤 `roundLogs=3`·`rewards.exp=3` 으로 바뀌었고
  스냅샷에 쓴 값(`inventory[x]=…`)이 런타임으로 샜다. 항목(라운드 로그 한 줄·포획 기록)은 push 뒤 고치지 않으므로 얕은 사본이면 된다.
  `actionLog`·`timeline` 은 전부터 배열 사본이었다. 재현: 이슈 본문의 `snapshot-probe.ts`.
- **전술 전투(`tacticsBattle`)는 일반 전투와 같은 수명 규칙을 따른다.** `playSceneTactics.playTacticsBattle` 은 씬
  `shutdown`/`destroy`(플레이 닫기·편집으로)에 격자 컨트롤러를 `destroy()` 해 캡처 단계 `keydown` 리스너를 떼고 `null` 로 끝난다.
  인터프리터는 `null` 이면 이벤트를 더 진행하지 않는다(`battleProcessing` 의 `null` 과 같다). 예전에는 승패 콜백에서만 정리해 플레이를
  세 번 닫으면 리스너 3개와 끝나지 않는 Promise 3개가 남았다.
- **전술 전투 중에도 게임 시계가 멈춘다** — `isGameTimePausedForRuntime` 이 `[data-testid='tactics-battle']` 를 본다. 격자는
  `.play-viewport` 층(`.play-stage` 바깥)에 붙으므로 판정 루트도 `.play-viewport` 로 올렸다(없으면 `.play-stage`).

## 전투 깊이 — 기술 도움말 · 「연계」 명령 · 연계 대기 · 약점 공략 · 결과 팡파레 (fs-battle-2, 2026-10-24)

사용자(폴른 스타 플레이): 「스킬 설명을 볼 수가 없다」「그냥 강하게 때린다가 끝이냐」「배우거나 레벨 업하면 화려하게」「연계기」.
전부 엔진·자료집·조수 기능이고, 폴른 스타는 데이터로 쓴다(`src/project/flagship/fallen/battleDepth.ts`).

- **기술 도움말 한 벌** `src/battle/skillHelp.ts` — `skillHelp(project, skill, user?)` → 이름·설명·비용(연계기는 「카엘 MP 3 · 엘레나 MP 5」)·꼬리표.
  꼬리표는 레코드에서 기계적으로 뽑는다(대상 → 속성 → 위력/회복 → 타수 → 급소 → 방어 무시 → 상태(지우기는 셋 넘으면 「외 N종」) → 능력 단계 → 흡수/반동/HP 대가 → 모음 → 행동 지연 → 무기 공명 → 약점 공략 → 재사용 …).
  전투 도움말 창·필드 메뉴 스킬 화면(`playerStatusMenuDetails.fieldSkillDescription`)·결과 「새 기술 습득!」 카드·자료집 연계기 미리보기·`list_combo_techs` 가 같은 문장을 쓴다.
  기본 속성 이름(Fire·Sword…)은 `elementDisplayName` 이 한글로 보인다(기술 배지와 같은 표).
- **전투 도움말 창** `battleCommandDom.syncBattleSkillHelp` — 기술·연계 하위 목록이 열려 있으면 명령 패널 **위**에 뜨고(패널 높이를 뺏지 않는다) 커서를 따라 바뀐다(`battleDom.markMenuCursor`). testid `battle-skill-help`(`-tags`·`-description`).
  **터치**: 기술 칸을 처음 탭하면 커서만 옮겨 도움말을 보이고, 커서가 이미 있던 칸을 다시 탭해야 쓴다 — 전역 목록 탭 규칙(`touchListTap`)이 커서를 옮기고, 커서 이동이 `markMenuCursor` → 도움말 창을 갱신한다. 마우스·키보드는 그대로 한 번에 쓴다.
- **「연계」 명령** — 연계기는 기술 목록에서 빠지고 루트 명령 `actor-command-combo`(아이콘 ✦) 아래 따로 열린다(`listedComboSkillIds`, 포켓몬 UI 제외). 준비된 연계기가 있으면 「N개」.
  **연계 대기**(`runtime.holdForCombo`, gauge 흐름): wait 모드에서는 메뉴 중 게이지가 멈춰 두 사람이 같이 준비되는 일이 게이지가 우연히 같을 때뿐이었다.
  준비된 연계기가 없고 동료가 준비 전(`comboPartnerNotReady`)이면 「연계」 = 「동료 기다리기」 — 그 배우는 게이지 100 그대로 충전 고리에서 빠지고(`heldForCombo`), 다음 아군 차례가 오면 풀려 그 바로 다음 차례를 받는다(차례 시작 처리는 다시 하지 않는다 `resumedFromHold`).
  기다릴 동료가 없으면 바로 풀린다. 스냅샷 `heldActorIds`, 배우 노드 `data-combo-held`(빛 맥동).
- **연계기 발동 연출** `src/player/battleComboCutIn.ts` — 타임라인 엔트리에 `comboActorIds` 가 2명 이상이면(행동당 한 번) 무대에 「연계!」/「트리플 연계!」 띠(참가자 × · 기술 이름), 화면 번쩍, 참가자 발밑 빛 고리와 솟는 별빛, 합성음 `combo`. 기술 그림은 기존 도트 연출(`retroChoreographyId`) 그대로.
- **연계 MP 나누기** `SkillRecord.comboMpCosts [{actorId, mp}]` — 참가자별 몫. 없는 참가자는 `mpCost`. `battleSkillMpCostFor(skill, user)` 가 단일 권위(장비 절반 적용).
- **약점 공략** `SkillRecord.exploitStates {stateIds, bonusPercent, consume?}` — 대상이 그 상태면 피해 ×(1+bonus/100), `consume` 이면 그 상태를 지운다(기술 자신의 상태 효과보다 먼저). 타임라인 `exploit:true` → 숫자 아래 「공략!」.
  「깔기 → 거두기」 짝(둔화 → 십자베기, 기절 → 광선 조준)을 만드는 수단이다.
- **쓰러뜨린 대상에게 상태를 걸지 않는다** — 피해 기술의 상태 효과는 대상 HP 가 남았을 때만(녹화에서 「쓰러뜨렸다!」 다음 「화상에 걸렸다!」가 떴다). gen1(몬스터 수집) 피해도 같다. 쓰러뜨린 타격의 부가 상태(화상 등)와 능력 단계는 걸리지 않는다.
- **결과 팡파레** `src/player/battleFanfareDom.ts` + `system.battleFanfare`(`src/project/battleFanfare.ts`, 기본값은 저장 안 함) — 도트 결과 화면의 레벨 업 창 넘기기 줄에:
  레벨 업 창 머리 「LEVEL UP!」 배너(빛줄기·파티클·능력치 줄 차례 등장) → 그 배우가 배운 기술마다 「새 기술 습득!」 카드(속성색 문장·비용·꼬리표·설명) → 이번에 해금 조건이 채워진 연계기마다 「새 연계기!」 카드(`newlyUnlockedCombos`).
  `levelUp`·`skillLearned`·`comboUnlocked`·`style`(burst·classic·minimal)·`sound`. 소리는 합성 `levelUp`·`skillLearned`·`combo`.
- QA: `scripts/qa/runtime/checkpoints/fallen-battle-depth.json`(데스크톱: 도움말·듀얼·연계 대기→트리플·레벨 업 팡파레), `-mobile`(세로, `context.hasTouch`)·`-landscape`. 새 op `click`(DOM 클릭)·`tap`(터치), 세트 `context` 는 브라우저 컨텍스트 옵션. 전투 op 계획 `combo:<skillId>` 는 「연계」 명령을 누른다(준비 전이면 연계 대기).

## 전투 연출 설정 — 달려드는 속도 · 얼굴 교차 컷인 · 화려한 연계 착탄 · 한 줄 도움말 · 성장 곡선 (fs-battle-3, 2026-10-25)

사용자(폴른 스타 시연): 「늑대가 고블린보다 느리네 — 빠른 것을 기준으로」「연계기 할 때 서로의 얼굴이 교차하는 느낌으로」「연계기는 좀 더 화려해야」「기술 도움말은 '카엘은 무엇을 할까?' 자리에 1줄로」「모바일 가로가 너무 작다」「레벨 오르면 왜 체력만 오르냐」.

- **설정 한 벌** `system.battleStaging`(`src/project/battleStaging.ts`, 기본값은 저장 안 함): `enemyLunge` fast(기본)|normal|classic · `comboCutIn` faces(기본)|band|off · `comboFx` spectacular(기본)|simple · `skillHint` line(기본)|window. 읽기는 `resolveBattleStaging`.
- **달려드는 속도** — `battleRetroMotion.measureEnemyReach`. 도트 괴물은 `pixelEnemyLungeProfile(lunge, motion)` 의 멈춤+px/ms(fast: dash 1.7·hover 1.4·기타 1.25·stomp 1.1, 140~420ms; classic = 예전 0.65/0.34/0.42/0.3·260ms 멈춤, 300~900ms). 사람 적(charset)은 `approachMsFor("dash")`. 둘 다 적 하나의 `EnemyRecord.lungeSpeedPercent`(25~300, 100 은 저장 안 함)로 나눈다. 폴른 스타 늑대 둘은 130%.
  실측(`data-enemy-lunges` 추적, 「적id:ms」 최근 12개): 전 늑대 939ms / 고블린 289~370ms → 후 늑대 268ms.
- **연계기 컷인** `battleComboCutIn.playComboCutIn` 이 앞당김 시간(ms)을 돌려준다(faces 1650 · band 900 · off 0). 시퀀서 훅 `entryLeadMs(entry)`(`battleSequencer.playTimelineEntries`)가 `onTimelineEntry` 뒤 그만큼 기다려 컷인이 행동 **전에** 끝난다.
  faces: 참가자마다 흉상 판(`.battle-combo-face`, `data-from` left/right 번갈아)이 대각으로 들어와 엇갈려 나간다 + 속도선·사선 + 제목 카드(작은 글 「듀얼/트리플 테크」 또는 `comboStaging.kicker` + 기술 이름) + 번쩍임·확대(`battle-combo-zoom`) + 참가자별 오라(그 배우가 해금 조건으로 쓴 기술의 속성 색).
  흉상은 `actorBustImage`: 외형 흉상 → `faceResourceId` 의 공용 표정 세트 흉상(「결의」 우선) → 48px 얼굴. 전투 시작 때 `preloadComboBusts` 로 미리 읽는다(첫 프레임 빈 판 방지).
- **착탄** `comboImpact(root, project, target, amount, critical, speed)` — `root.dataset.battleComboActive` 동안 `onDamageFeedback` 이 부른다. 첫 타: 번쩍임·참가자 색 모임 고리+핵+파편 16·흔들림(`comboStaging.shake`, 생략 = 트리플 heavy / 듀얼 light)·느린 화면(무대 애니메이션 `playbackRate` 0.3, 420ms; `slowMo:false` 로 끔)·합성음 `comboImpact`. 매 타: 피해 숫자 폭발. 적 엔트리나 다른 행동이 오면 `endComboAction`. 색은 `comboTint(skill)`(= `comboStaging.tint` → 속성 색 → 금색). reduced-motion 은 움직임을 끈다.
- **한 줄 도움말** `skillHelpOneLiner(project, skill, user)`(`src/battle/skillHelp.ts`) — 「MP6 · 적 전체 · 냉기 · 둔화」: 비용(연계는 MP3+5) · 범위 · 속성 · 특징 둘(약점 노림·상태·해제·능력 단계·흡수·행동 지연·N연타·합체·방어 무시·급소↑·무기 공명), 없으면 회복/위력. `battleCommandDom.syncBattleSkillHintLine` 이 메시지 창 맨 위에 `.battle-message-hint`(testid `battle-skill-hint`)로 질문 줄을 대신한다. 큰 도움말 창은 `skillHint: "window"` 일 때만. 필드 메뉴 스킬 화면의 긴 설명은 그대로.
- **터치 가로 전투 크기** — 따로 고치지 않는다. 모바일 일반 수정(9e7d458dd7, `landscapeTouchScale`: 가로에서 무대가 화면 높이를 채우고 조작은 반투명하게 겹침 `data-touch-overlay`)이 전투에도 그대로 적용된다. 2026-10-25 2판부터 가로 조작은 좌우 칸에만 있고 무대는 그 사이에 맞춘다(조작이 전투 창·적을 덮지 않음). 전투 전용 배율 갈래를 만들었다가 겹쳐서 뺐다.
  실측(`measureLayout`): iPhone 15 가로(852×393) 전투 장면 480×270 → 698×393, Galaxy(780×360) 480×270 → 640×360, 명령 단추 86×20 → 125×29 / 114×27. 남은 점: 반투명 조이스틱·B 가 명령 창 왼쪽 아래·파티 창 게이지에 조금 겹친다.
- **성장 곡선**(폴른 스타) `battleDepth.applyFallenGrowthCurves` — 기본 곡선 끝이 평평해 레벨 업에 HP 만 올랐다. 역할별 `FS_GROWTH`(L6 기준, 레벨당 증가가 L16 무렵까지 앞→뒤로 커짐)로 모든 능력치가 오른다. 엔진에 행운·마법 방어 칸은 없다(정신이 마법 공·방). 모의전 n=200: 보스 약 +6%p.
- QA: `fallen-battle-depth.json` 에 `lunge-wolves`·`lunge-goblins`, 세트 `fallen-battle-landscape-iphone15`·`-galaxy`·`fallen-battle-lunge-classic`. 새 op `measureLayout {selectors, label}` → 로그 `[measureLayout]` 에 요소 상자·글꼴·`enemyLunges`.

## 적 약점은 알아 가는 것 — 처음 맞힌 타격에서 발견 · 세이브 기록 · 공개 설정 (2026-10-25)

사용자: 「스킬 설명에서 몬스터의 약점까지 알려주는 건 좀… 몬스터 약점은 사용자가 알아가는 재미가 있는 거 아니냐」.

- **미리 알려 주지 않는다.** 기술 설명·한 줄 도움말·결과 「새 기술 습득!」 카드·아이템 설명에 「늑대 약점」「거미는 창에 약하다」처럼 적 이름을 들어 상성을 쓰지 않는다(폴른 스타 `battleRoles.ts`·`battleDepth.ts`·`battleItems.ts` 문장을 고쳤다). 기술 자신의 성질(비용·대상·속성·「둔해진 적 +50%」 같은 조건부 위력)은 남는다 — 한 줄 도움말의 약점 공략 꼬리표는 「민첩 하락 +50%」(옛 「… 노림」).
- **발견** `src/battle/weaknessDiscovery.ts` — 런타임이 피해 엔트리의 상성 배율을 속성·피해 종류로 나눠(`effectivenessParts`: `element:<id>` · `type:physical|magic`, 배율 1 은 빠짐) `BattleActionResultSnapshot.effectivenessParts` 에 싣는다(통상 공격·기술 두 곳, gen1/몬스터 경로는 제외). `recordAction` 이 아군 → 적 타격이면 `recordWeaknessDiscovery(knownWeaknesses, enemy.recordId, parts)` — 새 칸이면 타임라인 `weaknessDiscovered:true` → 시퀀서 피드백 → 숫자 아래 꼬리표가 「약점 발견!」·「저항 발견!」·「무효 발견!」(크게, `data-weakness-discovered`). 이후 타격은 늘 쓰던 「약점!」·「저항」.
- **기록** `PlaySession.knownWeaknesses` (적 레코드 id → key → 배율). `playSceneBattle` 이 `session.knownWeaknesses ??= {}` 객체를 `sessionState.knownWeaknesses` 로 넘기고 전투가 **그 객체에 직접** 적는다 — 보상 정산을 거치지 않으므로 져도 도망쳐도 남는다. 세이브 슬롯이 저장·복원한다(`saveSlots.ts`, 검증 `isKnownWeaknessesRecord` — 유한한 배율, 흡수처럼 음수도 포함). PP 검증(`isActorSkillPpRecord`, 0 이상)으로 읽으면 흡수 칸 하나가 장부 전체를 버린다. 세션이 없으면 그 전투만의 장부.
- **공개 설정** `system.battleStaging.revealWeakness`: never · afterDiscovery(기본) · always. 대상 고르기(`battleDom.syncWeaknessReveal`, 명령 패널을 만들 때마다)가 지금 명령(통상 공격 = 무기 속성·물리, 기술 = 속성·statistic 으로 물리/마법)의 `revealedEffectiveness` 를 적마다 구해 적 노드 위 칩(`battle-weakness-reveal`)과 대상 목록 줄 이름 옆(`.battle-weakness-row`)에 「약점」·「저항」·「무효」를 단다. afterDiscovery 는 아는 칸만 곱한다. 스냅샷 `knownWeaknesses` 가 그 객체다.
- QA: `fallen-battle-depth.json` `weakness-discovery`(첫 대상 고르기 칩 없음 `measureLayout reveal-before: null` → 화염검 「약점 발견!」 → 다음 화염검 대상 고르기 칩·목록 「약점」).
  2026-11-03 부터 폴른 스타는 `revealWeakness: never` 라 이 체크포인트의 「다음 대상 고르기 칩」은 뜨지 않는 것이 맞다(아래 절).
- **맞힌 뒤 상성 알림** `system.battleStaging.effectivenessFeedback`: show(기본, 저장 안 함) · hide. hide 면 표시 계층 세 곳이 상성을 말하지 않는다 — ① 시퀀서 `feedbackFromTimeline` 이 피드백에 `effectiveness`·`weaknessDiscovered` 를 싣지 않아 숫자 위 「약점!·약점 발견!·저항·무효」 꼬리표와 3세대 상성 타격음이 없다, ② `battleDom` 의 `describeEffectiveness` 가 꺼지고 `battleDirectorDom.effectivenessPhrase`·`shownEffectiveness` 가 「효과가 굉장했다!/별로인 듯하다…」를 붙이지 않는다(에메랄드 문장 포함), ③ 광역 요약 `groupSummaryLine` 의 「약점을 찔렀다!」·「효과가 별로인 듯하다…」를 뺀다. 피해 숫자·기모으기 예고 띠·끊김 문장·런타임 발견 장부(`knownWeaknesses`)는 그대로다. 판단은 `effectivenessFeedbackHidden(system.battleStaging)` 하나. 2026-11-10 폴른 스타 오너 「예고는 해야 맞지만, 약점을 보여줄 필요는 없음」. 자료집 `db-battle-staging-effectiveness-feedback`, 조수 `set_project_settings {battle:{staging:{effectivenessFeedback}}}`. 테스트 `test/battleEffectivenessFeedbackSetting.test.ts`.

## 폴른 스타 전투 체감 — 차분한 흐름 · 무기 계열 평타 특성 · 약점 문구 걷기 (2026-11-03)

사용자(폴른 스타 시연): 「무기별 특징이 전투에 잘 반영이 안 되는기분. 그리고 전투도 지금 너무 빠름. 그리고 전투에서 약점이건 뭐 이런걸 자세히 설명하면 곤란함.」

- **전투 흐름** `system.battleStaging.pace`: quick(기본, 저장 안 함) · steady. steady 는 `battleDom` 의 `motionTempo` 에 `BATTLE_STEADY_MOTION_TEMPO`(0.75)를 곱하고(행동 비트·이펙트 프레임 간격·착탄 오프셋이 같이 늘어난다 — 히트스톱·대사 읽기 시간은 그대로), `interludeScale` 을 도트 측면 0.6 대신 `BATTLE_STEADY_INTERLUDE_SCALE`(1)로 둔다(격파 대사 400 → 660ms, 적 차례 정리 156 → 260ms). 루트에 `data-battle-pace="steady"`. Shift 배속은 그 위에 그대로 곱해진다. 자료집 「전투 연출 → 전투 흐름」(`db-battle-staging-pace`), 조수 `set_project_settings {battle:{staging:{pace}}}`.
- **무기 계열 평타 특성**(폴른 스타 `fallen/weaponTraits.ts`, chronoBell 이 `applyFallenMobBalance` 다음에 부른다) — 기존 장비 칸만 쓴다: 검 급소 +10%p, 창 맞히면 30% 방어 하락, 지팡이 20% 스톱(최대 2차례, 보스는 상태 저항), 사출봉·석궁 35% 민첩 하락. 설명에 「평타: …」 한 줄. 장비 효과 `effectFlags.ignoreDodge` 는 전투 엔진이 읽지 않는다(편집기·타입만) — 창 설명에서 「회피 무시」를 뺐다.
- **약점 문구** — 폴른 스타는 `revealWeakness: never`. 아이템·기술·무기 설명과 보스 전투 중 대사에서 「늑대에게 잘 듣는다」「번개면 먹혀요」 같은 적별 상성을 뺐다. 맞힌 순간의 「약점 발견!」·「효과가 굉장했다!」·숫자 크기는 남는다. 던전 안 문서(수첩·명령서·다친 광신도)는 찾아 읽는 단서라 두었다.
- 실측(출하 player, 1440×900, 숲늑대×2+이끼 슬라임 통상 공격, `scripts/qa/runtime/fallen-combat-feel.probe.mjs`): 값은 PR 본문과 `~/claude-viz/fs2-overhaul/combat.md`.

## 효과음 자리 — 세션 → 프로젝트 표 → 기본 (2026-10-30)

전투·메뉴·필드 효과음은 사건마다 **자리**(`project.system.seCues`, `runtime-project-schema.md` 「효과음 자리 표」)를 찾는다. 순서: 세션 덮어쓰기(m2 「시스템 효과음 바꾸기」, 13자리만) → 프로젝트 자리 표 → 옛 저작 칸(메뉴 소리 `meta.oprnMenuSounds`·타이틀 소리·패배/도주 SE) → 몬스터 세트·내장 RTP 기본 → 합성. **자리 표가 빈 프로젝트는 소리가 바뀌지 않는다.**

- 전투(`battleJuice.authoredBattleCue`): 사건 → 자리 목록 `SE_CUES`. 새 사건 `hit-actor`(아군이 맞음 → `actorDamage` → `damage`)·`boss-collapse`(쓰러짐 연출 `bossSink` 인 적 → `bossCollapse` → `faint`). 몬스터 세트는 두 사건을 `hit-damage`·`faint` 와 같게 친다. 포켓몬 피해 박자(`playPokemonDamagePhase`)는 그대로 `hit-damage`.
- 기술 시전(`battleJuice.playSkillCastCue`, 명령 확정 순간): 속성 → `magic-<속성>`(`magicCueForElement`, 기본 속성 id·한국어 이름) → `cast`. 속성이 없어도 마력 계열(statistic mind)·마법 속성이면 `cast`. **자리 표에 소리가 있을 때만** 울린다 — 기술 애니메이션 소리는 그대로다.
- 메뉴(`runtimeJuice.emitRuntimeJuice` 의 `cue`): 저장 `save`, 불러오기 `load`, 장비·해제 `equip`, 아이템 사용 `useItem`, 상점 거래 `shop`, 메뉴 열기 `menuOpen` → 사건의 기본 자리(confirm…). 자리마다 세션 → 표 순.
- 그 밖(`player/seCuePlayback.playProjectSeCue`, 표에 있을 때만): 레벨 업 창 `levelUp`(없으면 합성), 아이템 늘리기 명령 `itemGet`(없으면 몬스터 세트), 전투 진입 `battleStart`(몬스터 전환음 대신), 문 `door`·`doorClose`(내장 CC0 문 소리 대신), 궤짝 뒤지기 `chest`, 「+ 아이템」 떠오름 `itemGet`.
- **발소리**(`player/footsteps.ts`): 한 칸을 다 걸은 뒤(비행선·탈것 제외) 그 칸 지형 기록의 `footstepSoundResourceId` → 지형 이름이 가리키는 `footstep-<표면>`(`footstepCueForTerrain`) → 무음. 180ms 안에 한 번, 효과음 채널 크기의 45%. 예전에는 지형 발소리 칸이 저장만 되고 런타임이 틀지 않았다.
- 자료집: 시스템 → 「시작 설정」의 「전투 오디오」(→ 「소리」 구획 링크) 아래 「효과음 자리 · 메뉴·화면/전투/마법·상태/필드·문」(`databaseSeCueTable.ts`). 기본·전투 BGM·승리·패배·도주 소리는 2026-11-24 부터 시스템 → 「소리」 구획에서 편집한다.

## 결투 규칙 — TroopRecord.duel (2026-10-30)

적 그룹(`TroopRecord`) 하나에 `duel` 객체를 붙이면 그 전투만 「결투」 규칙으로 돈다. 모든 필드는 선택이고, `duel` 이 없으면 예전 동작 그대로다(`normalizeTroopDuel` 이 빈 값을 버리므로 기존 JSON 은 바이트 그대로).

| 필드 | 뜻 |
| --- | --- |
| `yieldAtPercent` (1~100) | 행동이 끝난 뒤 적 HP 가 이 % 이하이면 그 적은 항복한다. 모든 적이 항복했거나 쓰러지면 승리. |
| `playerYieldAtPercent` (1~100) | 파티 전원이 이 % 이하이면 패배(`canLose` 와 무관하게 게임 오버 없음, 전투 뒤/패배 분기로 이어짐). |
| `forfeit` | 도망 명령이 「기권」으로 바뀌고 항상 성공한다. 결과는 escape → 기존 `escapeBranch`. |
| `roundLimit` | N 라운드가 지나면 남은 HP 비율 합으로 판정. 높은 쪽이 승리/패배, 같으면 escape. |
| `noItems` | 아이템 명령을 숨긴다(포켓몬풍 「가방」 포함). |

- 런타임(`battle/runtime.ts`): `markYieldedEnemies` 가 항복을 표시(`MutableBattler.yielded`, 스냅샷 `yielded:true`). 항복한 적은 표적·적 턴에서 빠진다. `judgeDuelRoundLimit`·`endDuelAsDefeat` 가 판정을 낸다. 스냅샷 `duel`(`BattleDuelSnapshot`)에 `duelTroop/forfeit/noItems/nonLethalDefeat` 가 실린다. 타임라인 사유 `duelRoundLimit`.
- 호스트: `player/battleDuel.ts` 의 `battleStepCanLose(project, step, session?)` 가 `playerYieldAtPercent` 전투를 항상 「지지 않는(게임 오버 없음)」 전투로 만든다. commandBattle·scheduledBattle·playSceneInterpreter·playSceneBattle 이 이것을 쓴다.
- 항복 표시: 걷기 칩 적은 정면(아래) 가운데 프레임으로 무릎 꿇는 자세(회색·눕힘 없음), 몬스터 그림은 멈추고 살짝 어두워진다.
- 결과 화면(`battleDirectorDom.ts`): 결투 그룹에서 보상이 전부 0(경험치 0·골드 0·드롭 없음)이면 빈 보상 목록 대신 한 줄 「결투 종료」 카드.
- 헤드리스 `simulate_battle`(`battle/simulate.ts`)도 같은 규칙을 따르고, 결투 그룹이면 `outcomes {victory, defeat, escape, undecided}` 를 돌려준다.
- 편집기: 적 그룹 탭의 접이식 「결투 규칙」(`databaseTroopRecordView.ts` `duelRulesField`, `updateTroopRecord` 가 `duel` 을 그대로 덮는다).
- 조수: `upsert_troop.troop.duel {yieldAtPercent, playerYieldAtPercent, forfeit, roundLimit, noItems}`(고정 속성, `additionalProperties:false`), 지우기는 `clearFields:["duel"]`.

## 적 피해 대상 추첨 · 전투 부활약 · 여관 상태 해제 (fs2 스웜 R2, 2026-11-04)

- 적 피해 대상(`battle/enemyTargetDraw.ts` `drawDamageTargetIndex`): 행동 고르기는 계획 점수 argmax 그대로이고, 고른 계획이 상대편 단일 피해(일반 공격·단일 damage 기술)일 때만 대상을 다시 뽑는다. 도발 필터 뒤 후보에서 막타 가능 후보가 있으면 그중 점수 최고(rng 없음), 없으면 점수² 비례로 뽑되 기대 피해가 있는 후보는 최소 15%. 후보 하나·gen1 은 rng 를 쓰지 않는다. `targetRate` 는 쓰지 않는다. 회복·부활·상태 대상은 argmax.
- 전투 부활약: `itemAllowsBattle` 은 `onlyEffectiveOnDeadActors` 약도 occasion battle/always 면 허용한다. 런타임 `deadOnlyItemResolution` 이 대상 후보·자동 대상을 쓰러진 아군으로 좁힌다(살아 있는 동료에게 쓰지 못한다).
- 여관(`player/playSceneCommerce.ts`): 숙박은 파티의 상태를 전부 푼다(RM2003 FullHeal, 엔진 `recoverAll` 과 같다). 해제 문구의 「휴식」만 보던 옛 규칙은 없어졌다.
- EXP 레벨 바닥(`project/actorModel.ts` `floorActorExperience`): 시작·changeLevel(필드·전투)·합류·QA 체크포인트·액션 전투 적립이 EXP 를 그 레벨 누적 바닥 이상으로 맞추고, 저장 불러오기가 한 번 맞춘다(내리지 않는다).

## 적 몸짓 엔진 — 그림 한 장 적도 숨 쉬고 달려들고 쓰러진다 (monster-motion-engine, 2026-11-07)

오너가 `monster-motion-3ways.html` 에서 본 「엔진 몸짓」(정지 적에 숨쉬기·달려듦·피격 번쩍·쓰러짐)을 설정 하나로 만들었다.

- **설정** `system.enemyStillMotion`(`src/project/enemyStillMotion.ts`): `all`(기본) · `stillOnly` · `off`. 기본값은 저장하지 않는다(`databaseRecordModel` 정규화). 편집기 「전투 화면 → 전투 연출」 카드의 「적 그림 움직임」(`db-battle-enemy-still-motion`), 조수 `set_project_settings` 의 `battle.enemyStillMotion`.
- **허용 목록(오너 선택 A, 2026-11-08)** `ENEMY_MOTION_RECORD_IDS` = `enemy_fs_wolf`(숲늑대)·`enemy_fs_boar`(엄니멧돼지). 엔진은 적 노드의 `data-record-id` 가 이 목록에 있을 때만 움직인다 — 오너 지시 「A로 몬스터 2마리만」. 몬스터별 수치는 없고 목록은 「누가 받는가」만 정한다. 넓힐 때는 이 목록에 레코드 id 를 더한다.
- **두 단계** `stillMotionLevel(node, image, mode)`(허용 목록 밖이면 항상 `off`):
  - `full` — 칸이 없는 그림 한 장(업로드 단일 그림 등). 숨쉬기 1px · 예비동작 −2px · 달려듦 · 피격 반동 + 흰 번쩍(filter) · 쓰러짐 기울기 −18° + 아래부터 사라짐(opacity·clip-path).
  - `translate` — 칸 있는 그림(`data-pixel-enemy`·`data-charset-enemy`·`data-battler-extended`·`data-battler-anim`). **정수 이동·기울기만**, 그리고 `composite: "add"` 로 **더한다**. 이 그림들은 이미 자기 이동(바깥 노드 돌진 CSS)·진동(이미지 `translate` WAAPI `vibrateStruck`)을 갖고 있어서, replace 로 걸면 그 연출을 덮는다(측정으로 확인).
  - `off` — `stillOnly` 의 칸 그림, `off` 모드, 또는 reduced-motion.
- **안 건드리는 것**: 칸(`background-position`), `scale`(숨쉬기 CSS), 보스 무대가 소유한 filter(`stageOwnsFilters`: `bossSink` 적, 큰 보스 무대, 등장 연출 중)에는 filter·opacity 를 얹지 않는다.
- **접근성**: OS `prefers-reduced-motion` 또는 플레이어 설정 `reduceMenuMotion` 이면 아무것도 걸지 않는다(`prefersReducedBattleMotion`).
- **구현**: `src/player/battleEnemyStillMotion.ts`(WAAPI, 노드당 애니메이션 하나, 표식 `data-enemy-anim`), `battleRetroMotion.ts` 가 적 비트(approach→예비동작, impact→달려듦, recover→복귀)·`retroDamage`(피격·쓰러짐)에서 부르고, `battleDom.destroy` 가 `clearEnemyMotion` 으로 정리한다.
- **QA**: `scripts/qa/runtime/mmeng_record.mjs`(player.html 실경로, 모드·적·칸 제거 여부를 바꿔 프레임 연사 + 적별 translate/rotate/filter/scale/background-position 측정). 비교 페이지 http://mdc-server:18301/monster-motion-engine.html
