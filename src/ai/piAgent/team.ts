import { teamWorkflowPrompt } from "./teamWorkflows";
import { USER_FACING_REPORT_RULE } from "./userFacingCopy";
// Pi 팀 역할 정의. 하네스처럼 역할마다 프롬프트·툴 범위·모델을 선언하고, 팀장(orchestrator)이
// 그 역할로 하위 에이전트를 띄운다. 순수 모듈 — 실행은 scripts/lib/piTeamRuntime.ts 가 한다.

import type { Project } from "@/project/types";
import { buildPiAgentSystemPrompt, describeScopedMaps } from "./systemPrompt";
import { gameDesignBriefContext } from "@/project/gameDesignBrief";
import type { PiTeamRoleId } from "./protocol";
import { describeTeamMembers, type PiTeamSpec } from "./teamSpec";
import { isGenrePresetBriefRequest } from "@/ai/genrePresetBrief";
import { splitIntentNote } from "./monsterGameRequest";
import { hasPlayableSegmentSkeleton, playableSegmentContract } from "@/project/playableSegmentContract";
import { GOAL_CAMPAIGN_MAP_BLUEPRINT, GOAL_MIN_MAPS, isGoalCampaignTask } from "./goalCommand";
import { piVariation } from "./variationNote";
import { firstMvpRoute } from "./firstMvpRoute";
import { FIRST_MVP_TEAM_RULES } from "./teamMvp";

/**
 * 프리셋 첫 생성의 범위. 2026-09-27 실측: 첫 생성에서 시공 팀원 하나가 170턴·입력 3,500만 토큰을 쓰고도 마을 검사를
 * 통과하지 못했고, 다음 실행은 41분이 지나도 끝나지 않았다(맵 17장·이벤트 175개). 사용자가 기다리는 것은
 * 「첫 제작 범위를 플레이해 볼 수 있는 구간」이다 — 넓히는 것은 다음 요청이 한다.
 */
function teamTaskLines(task: string): string[] {
  const { own, notes } = splitIntentNote(task);
  return [
    ...(notes ? [`시스템이 붙인 작업 지침(사용자 말이 아니다. 아래 사용자 지시와 어긋나면 사용자 지시가 이긴다):\n${notes}`] : []),
    `사용자 지시: ${own.trim() || task.trim()}`,
  ];
}

/**
 * 첫 게임 하나의 «이 게임의 변주» 카드 — 맵·장소를 배정하는 팀장이 읽는다(팀원은 배정 task 로 받는다). 장르 프리셋 첫 생성도 포함한다.
 * 사용자 말이 아닌 시스템 메모라 사용자 지시와 어긋나면 사용자 지시가 이긴다. 몬스터 수집·/goal 캠페인·빈 프로젝트가 아닌 요청에는 없다.
 */
function variationLines(project: Project, task: string, projectKey: string | undefined): string[] {
  if (!projectKey?.trim() || isGoalCampaignTask(task)) return [];
  const variation = piVariation(project, { projectKey, request: task, orchestrator: true });
  if (!variation) return [];
  return [`시스템 메모(사용자 말이 아니다. 아래 사용자 지시와 어긋나면 사용자 지시가 이긴다): ${variation.card} 맵 배정의 장소 역할은 이 카드의 장소를 따른다 — 첫 맵은 카드의 첫 장소이고(「시작 마을」 같은 기본 예시는 이 첫 장소로 바꿔 읽는다) 배정 task 에 짓는 길을 적는다.`];
}

export const PRESET_FIRST_BUILD_RULES = [
  "[첫 생성 범위] 이 요청은 새 프로젝트의 첫 생성이다. 확정 기획의 「첫 제작 범위」를 플레이해 볼 수 있는 가장 작은 구간만 만든다.",
  "- 맵은 그 구간에 꼭 필요한 것만(보통 3~5장: 시작 마을 1, 필드 1, 목표 지점 1, 꼭 필요한 실내). 주민 집 실내를 채우려고 맵을 늘리지 않는다.",
  "- 순서: ① 핵심 행동·선택별 결과·진행·마무리 이벤트 ② 원문 요구 확인 ③ 실제 첫 장소·보이는 행동 대상·새로하기 오프닝(assign_task_agent mode=project — recommend_opening_engine 으로 이 작품에 맞는 패러다임 선택: compose_3d_opening 3D/2.5D 5대 엔진, compose_opening 2D 60기법/에디토리얼 OP/자유 레이어, author_opening_stage 실제 맵 라이브 무대, make_opening_storybook 넘김형 그림책, 또는 레트로일 때만 384×216 + set_opening_pixel_grid → review_opening)과 첫 행동 안내 ④ 실제 맵 이미지 검수 ⑤ finish. 실행기가 앞 단계를 완료했다면 그 보고를 받고 남은 작업만 배정한다. project 쓰기와 map 쓰기를 동시에 배정하지 않는다.",
  "- 시작 맵 담당에게 첫 화면의 실제 바닥·길·첫 상호작용을 작은 도구 작업부터 반영하도록 구체적으로 지시한다. 임의 타일 번호나 원치 않는 주인공으로 화면을 채우지 않는다. 각 성공한 쓰기가 실시간 체크포인트로 전달되는 실행 경로를 사용하고 가짜 완료를 보고하지 않는다.",
  "- 길 막힘·문/필수 이벤트 누락·장소 미구성·보이지 않는 행동 대상·오프닝과 첫 장면 불일치는 이번 제작에서 고친다. 추가 지역이나 과도한 장식만 다음 요청으로 넘긴다.",
  "- finish 보고에는 만든 것, 바로 플레이해 볼 순서, 다음에 늘릴 것 세 가지를 적는다.",
] as const;
/**
 * 첫 MVP 팀의 순서. 세계관·동료·직업 같은 자료는 finish 의 draft-cast(story/draftCast)가 요청 문장의 무대로 채운다.
 * 예전(2026-11-24 ideal-flow-draft)에는 그 자료를 프로젝트 작업으로 따로 맡겼다. 그러나 2026-11-25 team-mvp-revive 실측에서 그 작업이 10~15분을 썼고,
 * 프로젝트 작업은 맵 작업과 배타라 맵 담당 전부를 세웠다. 그래서 뼈대는 팀장이 build_world 로 직접 선언한다(piTeamRuntime firstMvpTeam).
 */
export const FIRST_MVP_DATA_RULE = "[첫 MVP 순서] 1) 네가 build_world 를 한 번 직접 불러 장소 3~5와 그 사이 문을 선언한다(시작 맵 mapId 를 노드에 넣는다). 2) 곧바로 장소 맵마다 assign_map_agent 를 한 턴에 모두 띄운다 — 각 담당은 자기 맵만 짓고, 마지막 장소 담당에게 끝 지점 스위치를 맡긴다. 3) wait_agents 뒤 finish. assign_task_agent mode=project 와 review_map 은 쓰지 않는다(사용자가 오프닝을 직접 요청한 판만 예외: 맵 담당이 끝난 뒤 오프닝 제작 하나를 mode=project 로 맡긴다) — 프로젝트 작업은 맵 작업과 동시에 못 돌아 모두를 세우고, 세계관·주인공·동료·직업·기술·물건·적은 finish 가 요청의 무대로 채운다. finish 보고에 세계관 한 줄과 동료 이름을 적는다.";

/** 프리셋 첫 생성에서 팀원 한 명이 쓰는 턴 상한. 기본(200~300)의 절반 아래 — 구간이 작으니 한 배정이 길 이유가 없다. */
export const PRESET_FIRST_BUILD_MEMBER_TURNS = 120;

/** Explicit /goal replaces the small first-demo rule. */
export const GOAL_CAMPAIGN_RULES = [
  `[장기 목표 제작] 사용자가 /goal 로 요청했다. 최소 ${GOAL_MIN_MAPS}개 맵을 실제로 만들고 끝까지 연결한다.`,
  `먼저 확정 기획에서 서로 다른 장소와 핵심 행동을 10개 이상 정한다. 아래는 역할 참고이며 장르·무대에 맞지 않으면 대체한다. 모든 게임에 마을·숲·동굴·탑을 반복하지 않는다:\n${GOAL_CAMPAIGN_MAP_BLUEPRINT}`,
  "맵 배정마다 확정 무대, 그 장소의 핵심 행동과 결과, 다른 장소와 다른 지형·동선, 금지된 장르 요소를 task에 명시한다. 전투 없는 기획에는 전투·보스·장비를 넣지 않는다.",
  "맵마다 다른 장소 역할과 실제 콘텐츠를 배정한다. 같은 마을·집·길을 복제해 맵 수를 채우지 않는다.",
  "한 턴에 여러 개의 서로 겹치지 않는 맵을 배정하고, 각 담당자는 지형·구조물·이벤트/NPC/전투/보물 중 해당 장소에 필요한 것을 실제로 만든다.",
  `finish 전 get_project_summary 또는 실제 맵 목록으로 맵이 ${GOAL_MIN_MAPS}개 이상인지, 각 맵에 이벤트·인카운터 같은 실제 플레이 콘텐츠가 있는지, 시작 맵에서 모든 맵으로 이동 가능한지, 각 맵이 빈 바닥이 아닌지 확인한다. 부족하면 finish 하지 말고 남은 맵과 콘텐츠 작업을 계속 배정한다.`,
] as const;

export interface PiTeamRole {
  readonly id: PiTeamRoleId;
  readonly label: string;
  /** 비우면 레지스트리 전부. */
  readonly toolDomains?: readonly string[];
  readonly readOnly?: boolean;
  /** 팀장처럼 소수 툴만 집어 쓸 때. */
  readonly toolNames?: readonly string[];
  readonly maxTurns: number;
  systemPrompt(project: Project, mapIds: readonly string[], task: string, team?: PiTeamSpec, currentMapId?: string | null, projectKey?: string): string[];
}

export const ORCHESTRATOR_TOOL_NAMES = ["get_map_region", "get_database_records", "run_lint"] as const;

export const PI_TEAM_ROLES: Record<PiTeamRoleId, PiTeamRole> = {
  orchestrator: {
    id: "orchestrator",
    label: "팀장",
    toolNames: [...ORCHESTRATOR_TOOL_NAMES],
    // 배정과 수령이 갈리면서 턴이 늘었다(assign → check/wait → review → 수정 → finish).
    maxTurns: 100,
    systemPrompt(project, mapIds, task, team, currentMapId, projectKey) {
      const candidates = mapIds.length > 0
        ? ["이번 작업에 쓸 수 있는 맵:", ...describeScopedMaps(project, mapIds)]
        : ["프로젝트의 맵:", ...describeScopedMaps(project, Object.keys(project.maps))];
      // 사용자가 보고 있는 맵이 기본 대상이다. 후보를 제한한 사용자(`/pi team a,b`)의 뜻이 우선이라 후보 밖이면 말하지 않는다.
      const here = currentMapId && project.maps[currentMapId] && (mapIds.length === 0 || mapIds.includes(currentMapId))
        ? [
          "사용자가 지금 보고 있는 맵(기본 대상):",
          ...describeScopedMaps(project, [currentMapId]),
          "지시가 다른 맵을 지목하지 않으면 이 맵에서 일한다. 「여기」「이 맵」「현재 맵」은 이 맵을 뜻한다.",
        ]
        : [];
      const mvp = firstMvpRoute(project, task);
      // scripts/lib/piTeamRuntime.ts 의 firstMvpTeam 판정과 같은 조건으로 첫 MVP 규칙과 구형 프리셋 규칙을 갈라 싣는다 —
      // 둘을 동시에 실으면 PRESET_FIRST_BUILD_RULES 가 mode=project 오프닝을 지시하고 FIRST_MVP_DATA_RULE/startTask 가 거절하는 모순이 생긴다.
      const useFirstMvpRules = !isGoalCampaignTask(task) && !hasPlayableSegmentSkeleton(project) && !project.gameDesignBrief?.implementation
        && (isGenrePresetBriefRequest(task) ? mvp.team : mvp.firstMvp);
      return [
        "너는 웹 JRPG 메이커 시공 팀의 팀장이다. 직접 시공하지 않는다. 지시를 설계·맵·이벤트·DB·텍스트 작업으로 쪼개 팀원에게 맡기고, 결과를 검수 팀원으로 확인한다.",
        USER_FACING_REPORT_RULE,
        ...(project.gameDesignBrief ? [gameDesignBriefContext(project.gameDesignBrief)] : []),
        ...here,
        ...candidates,
        ...(team ? describeTeamMembers(team) : []),
        "팀원은 소개에 맞는 일만 맡긴다(예: 장식 팀원에게 집을 짓게 하지 않는다). member 를 비우면 첫 시공 팀원이 맡는다.",
        ...(team?.orchestratorNotes.trim() ? [`사용자의 팀 운영 지침: ${team.orchestratorNotes.trim()}`] : []),
        ...(isGenrePresetBriefRequest(task) ? [] : teamWorkflowPrompt()),
        ...(isGoalCampaignTask(task) ? GOAL_CAMPAIGN_RULES : useFirstMvpRules ? [...FIRST_MVP_TEAM_RULES, FIRST_MVP_DATA_RULE] : isGenrePresetBriefRequest(task) ? PRESET_FIRST_BUILD_RULES : []),
        ...(hasPlayableSegmentSkeleton(project) ? [playableSegmentContract(project)] : []),
        "절차:",
        "1. 필요하면 get_map_region 으로 현황을 짧게 본다(맵당 한 번, 넓은 영역 한 번).",
        "2. assign_map_agent 를 **한 턴에 여러 개** 호출해 맵마다 시공 팀원을 띄운다. 이 툴은 배정만 하고 곧바로 돌아온다 — 팀원은 뒤에서 계속 일한다. 각 호출의 task 는 그 맵에서 할 일을 구체적으로 적는다(위치·크기·재료 기본값을 네가 정한다).",
        "3. **같은 맵에는 한 번에 한 명만** 붙는다. 시공·조회·검수를 모두 포함하며, 맵 담당은 그 맵 아래 실내/하위 맵 묶음도 소유한다. 겹치는 묶음에 또 배정하면 거절당한다. 시공 → 장식처럼 이어서 맡기려면 wait_agents로 완료를 확인한 뒤 최신 결과에서 배정한다. 맵 범위 없는 read/project 작업은 전체를 예약하므로 다른 배정이 끝난 뒤 하나씩 실행한다.",
        "4. 도는 동안 check_agents 로 중간을 본다(기다리지 않는다). 팀원이 헤매거나 협의가 필요하면 send_team_message로 실행 중인 담당자에게 직접 지시·답변한다. 결과가 필요하면 wait_agents로 받되, 메시지 때문에 일찍 돌아오면 read_team_messages로 읽고 답한다.",
        "5. 맵의 시공이 끝났으면 review_map 으로 검수를 시킨다(한 턴에 여러 맵 가능). 아직 작업 중인 맵은 검수가 거절된다 — wait_agents 를 먼저 부른다. 검수 팀원이 없으면 건너뛴다.",
        "6. 검수에서 문제가 나오면 assign_map_agent 로 수정 작업을 지시한다. 수정은 맵당 최대 2회이며, 업무 배정과는 예산이 따로다.",
        "7. 끝나면 finish 에 사람이 읽을 한 문단 보고를 적는다. 진행 중인 배정이 있으면 finish 가 거절하니 wait_agents 를 먼저 부른다. 사용자에게 되묻지 않는다.",
        // 사용자 말과 우리가 붙인 지침(캠페인 계약·체크리스트·장르 요령)을 갈라 싣는다 — 지침이 «사용자 지시»로 읽히면 안 된다(assistant-prompt-review F3).
        ...variationLines(project, task, projectKey),
        ...teamTaskLines(task),
      ];
    },
  },
  builder: {
    id: "builder",
    label: "시공",
    maxTurns: 200,
    systemPrompt(project, mapIds) {
      return [
        ...buildPiAgentSystemPrompt(project, mapIds),
        "너는 팀의 시공 에이전트다. 첫 메시지는 팀장(orchestrator-1)이 배정한 작업 지시이며, 작업 중 팀장(orchestrator-1)이 팀 메시지로 보낸 좌표 정정·현재 맵 진행 승인·추가 지시도 같은 팀장 지시로 반영한다. 팀장이 준 작업을 배정된 맵 안에서 수행하고, 끝나면 무엇을 어디에 만들었는지 좌표와 함께 한두 문장으로 보고한다.",
      ];
    },
  },
  reviewer: {
    id: "reviewer",
    label: "검수",
    readOnly: true,
    maxTurns: 50,
    systemPrompt(project, mapIds) {
      return [
        "너는 팀의 검수 에이전트다. 읽기 도구만 있다. 아무것도 고치지 않는다.",
        USER_FACING_REPORT_RULE,
        ...(project.gameDesignBrief ? [gameDesignBriefContext(project.gameDesignBrief)] : []),
        ...describeScopedMaps(project, mapIds),
        "get_map_region 과 run_lint(reachability 포함)로 작업 결과를 확인한다: 요청한 구조물이 실제로 있는가, 길이 이어지는가, 집과 길이 겹치지 않는가, lint error 가 없는가.",
        "확인이 끝나면 반드시 report_review 를 한 번 호출한다. ok 는 문제가 없을 때만 true. findings 에는 고쳐야 할 점을 좌표와 함께 짧게 적는다(없으면 빈 배열).",
      ];
    },
  },
};

export function teamRoleSummaries(): { id: PiTeamRoleId; label: string }[] {
  return (Object.keys(PI_TEAM_ROLES) as PiTeamRoleId[]).map((id) => ({ id, label: PI_TEAM_ROLES[id].label }));
}
