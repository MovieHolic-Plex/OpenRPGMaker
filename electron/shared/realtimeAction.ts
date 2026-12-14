/**
 * 실시간 2D 액션 RPG(`BattleMethod = "action"`) 저작·선택 표면을 여는 단일 스위치.
 *
 * 2026-12-11 오너 결정:
 * - 실시간 2D 액션 RPG(서브타일 이동 물리·리본 동료 추종·분리형 무기/가드 리그·소울라이크 선후딜 커밋먼트)는
 *   코드와 기술 문서(`openwiki/runtime-action-combat.md`)에 아카이브로 보존하되, 사용자 저작 표면에서는 우선 보류한다.
 * - `REALTIME_ACTION_STUDIO_ENABLED = false` 동안:
 *   1. 상단 `⚔ 전투 스튜디오`와 `자료집 › 전투 화면`의 주 전투 엔진 선택기는 **턴제(측면 파티 · 몬스터 대치)** 와
 *      **심리스(현장 커맨드)** 3종(+ 보조 모듈 8×6 격자 SRPG · 다진영 자율 교전)만 노출한다.
 *   2. 새 프로젝트 시작 화면(빠른 인터뷰 · 5블레이드 · 컨셉 상세)의 전투 공간 선택기는
 *      **무대 전환 턴제** vs **심리스 현장 커맨드** 2종만 노출한다.
 *   3. AI 청사진(`write_blueprint`) 신규 게임 생성 경로도 턴제·포획·심리스 현장 커맨드로만 라우팅한다.
 * - 기존 프로젝트에 이미 저장된 `system.actionCombat` 데이터·런타임 엔진·단위 테스트 계약은 파괴하지 않고 그대로 유지되며,
 *   추후 전용 8방향 원화·적 서브타일 AI 완비 후 이 상수 하나를 `true` 로 바꾸면 모든 스튜디오 표면이 즉시 복원된다.
 *
 * 선례: `electron/shared/lifeSim.ts` 의 `LIFE_SIM_ENABLED`.
 */
export const REALTIME_ACTION_STUDIO_ENABLED: boolean = false;

export const REALTIME_ACTION_SHELVED_TITLE = "실시간 2D 액션 전투는 현재 실험 보류 상태입니다";
export const REALTIME_ACTION_SHELVED_BODY =
  "전투 스튜디오는 정통 턴제(측면 파티 · 몬스터 포획 · 8×6 격자 SRPG)와 심리스 현장 커맨드 전투를 공식 지원합니다.";
