// 첫 MVP 생성인지와, 그 요청을 팀으로 돌릴지를 정하는 순수 판정이다.
// 2026-11-24 에 팀 경로가 v2 MVP 규칙(엔딩 없음·끝 지점 mvp_reached·3~5맵)을 비켜 가 단일로 되돌렸다. 2026-11-26 team-mvp-revive-r3 에서
// 팀이 세계 뼈대를 런타임 생성기로 미리 짓고(teamMvpPrebuild.ts) 첫 MVP 관문을 지키게 되어 다시 팀이다 — 몬스터 수집만 단일.
// 장르 프리셋 첫 요청은 원래(#4973 전)부터 팀이다.
import type { Project } from "@/project/types";
import { isGenrePresetBriefRequest, isStartScreenRequest } from "@/ai/genrePresetBrief";
import { isFreshProject } from "@/ai/v2/request/scope";
import { isGoalCommand } from "./goalCommand";
import { isMonsterRequestTurn, withoutIntentNote } from "./monsterGameRequest";
import { explicitNonBeodeulTileset } from "./teamMvpPrebuild";
import { deckFromHeader } from "@/ai/variation/pick";

export interface FirstMvpRoute {
  /** 빈 프로젝트에서 게임 하나를 만드는 첫 요청이다(작업 카드의 «MVP까지 만들었어요» 문구). */
  readonly firstMvp: boolean;
  readonly team: boolean;
  readonly why: string;
}

/**
 * 빈 프로젝트(이벤트·엔딩 없음)에서 게임 하나를 만들라는 요청은 첫 MVP 다 — JRPG 모험·회상은 팀, 나머지 장르(몬스터 수집 포함)는 v2 단일.
 * 장르 프리셋 첫 요청도 팀이다. /goal 은 자기 경로(장기 캠페인 팀)가 따로 정한다.
 * 2026-11-30 하네스 걷기 §10 1번: 게임 하나인지를 요청 낱말(wantsWholeGame)로 가르지 않는다. 경로는 모델이 선언하기 전에 정해지므로
 * 앱이 붙인 표지만 본다 — 장르 프리셋 기획(«장르 프리셋:»)과 첫 화면 요청(«사용자 의도:»). 대화창의 한 줄 요청은 v2 단일이 declare_turn 으로 범위를 정한다.
 */
export function firstMvpRoute(project: Pick<Project, "maps" | "endings"> & { readonly system?: Pick<Project["system"], "genre"> }, text: string): FirstMvpRoute {
  if (isGoalCommand(text)) return { firstMvp: false, team: false, why: "goal command routes itself" };
  if (!isFreshProject(project as Project)) return { firstMvp: false, team: false, why: "project already has events or endings" };
  // 2026-11-26 team-mvp-revive-r3: 팀이 세계 뼈대를 런타임 생성기로 짓고(teamMvpPrebuild.ts) 첫 MVP 관문을 지키며 단일보다 빨랐다 — 몬스터 수집은 자기 캐페인 경로라 단일을 유지한다.
  // 2026-11-29: 확정 기획(장르 프리셋:) 첫 생성도 빈 프로젝트면 같은 기준을 따른다 — 무조건 구형 팀으로 보내지 않고 v2 단일 / 첫 MVP 팀으로 나눈다.
  if (isGenrePresetBriefRequest(text) || isStartScreenRequest(text)) {
    const monster = project.system?.genre === "monster-collect" || isMonsterRequestTurn(text);
    if (monster) return { firstMvp: true, team: false, why: "monster-collect first build stays on the v2 single campaign path" };
    // 팀은 첫 MVP 3연속 합격을 잰 장르(JRPG 모험 · 회상)만 — 호러는 팀 2/2 가 끝 지점에 못 닿은 채 관문 두 번 거절 뒤 나갔다(2026-11-26 variant-remeasure after3).
    // 장르 프리셋 요청은 adventure-jrpg 또는 명시적 모험/JRPG 요청일 때만 adventure 덱 기본값을 허용한다 —
    // 비회상 스토리 어드벤처나 일반 프리셋 팀 실행("장르 프리셋: 작은 첫 구간")이 adventure 팀으로 오분류되지 않게.
    const cleaned = withoutIntentNote(text);
    // sky_island·sf_station 등 비버들항 전용 타일셋이 명시된 기획은 버들항 전용 프리빌더(teamMvpPrebuild)가 뭉개지 않도록 v2 단일(전용 구성기/villageCanvas)로 보낸다.
    const themedTileset = explicitNonBeodeulTileset(cleaned);
    if (themedTileset) {
      return {
        firstMvp: true,
        team: false,
        why: `whole game with explicit themed tileset (${themedTileset}): v2 single uses that world's composer instead of the Beodeul team prebuilder`,
      };
    }
    const headerDeck = deckFromHeader(cleaned);
    const deck = headerDeck ?? (project.system?.genre === "adventure-jrpg" ? "adventure" : undefined);
    return deck === "recall" || deck === "adventure"
      ? { firstMvp: true, team: true, why: `whole game on a fresh project (${deck}): team prebuilds the world and keeps the first-MVP gates` }
      : { firstMvp: true, team: false, why: `whole game on a fresh project (${deck ?? "no genre"}): v2 single until the team path is measured for this genre` };
  }
  return { firstMvp: false, team: false, why: "not a start-screen or genre-preset first request" };
}
