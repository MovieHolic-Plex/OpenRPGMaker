// editor/tools/qaTools.ts
// AI 조수·미래의 전용 QA 조수가 헤드리스 정적/자동플레이 QA(runGameCheck)와
// 라이브 테스트 실행 창(window.__oprnQa / window.__oprnDebug)을 직접 구동하기 위한 도구 묶음.
// 두 도구 모두 프로젝트 데이터를 직접 변형하지 않는 읽기/진단 모드(mode: "read")다.

import { runGameCheck } from "@/qa/gameCheck";
import type { QaControlPatch, QaSaveSlotIndex, QaSpeedMultiplier, RuntimeQaWindowApi } from "@/player/qaRuntimeControls";
import type { RuntimeDebugHook } from "@/player/playSceneTestHooks";
import type { Project } from "@/project/types";
import type { ToolDefinition, ToolExecResult } from "./types";

type QaWindow = Window & {
  __oprnQa?: RuntimeQaWindowApi;
  __oprnDebug?: RuntimeDebugHook;
};

function liveQaWindow(): QaWindow | undefined {
  if (typeof window === "undefined") return undefined;
  return window as QaWindow;
}

function optionalString(value: unknown): string | undefined {
  return typeof value === "string" && value.trim() ? value.trim() : undefined;
}

function optionalInt(value: unknown): number | undefined {
  return typeof value === "number" && Number.isFinite(value) ? Math.trunc(value) : undefined;
}

const runGameQaTool: ToolDefinition = {
  name: "run_game_qa",
  description:
    "프로젝트 전체를 헤드리스 게임 검사기(runGameCheck)로 점검해 막힘(blocker)·경고(warning)·참고(info) 목록과 정확한 위치(mapId·eventId·x·y)를 돌려준다. " +
    "autoPlay:false(기본)는 맵 연결·도달성·이벤트 명령·진행 조건·장르 규칙·기본값 누수를 수십 ms 안에 정적 검사한다. " +
    "autoPlay:true 는 엔딩까지 헤드리스 자동 플레이까지 함께 돌려 실제 완주 가능 여부를 검증한다.",
  mode: "read",
  domains: ["system", "event", "quest", "map"],
  invalidArgsExample: { autoPlay: false, severity: "blocker", maxFindings: 20 },
  parameters: {
    type: "object",
    properties: {
      autoPlay: {
        type: "boolean",
        description: "true 면 엔딩까지 헤드리스 자동 플레이를 함께 수행한다(기본 false = 고속 정적 QA)",
      },
      autoPlayBudgetMs: {
        type: "integer",
        minimum: 1000,
        maximum: 60000,
        description: "autoPlay:true 일 때 시간 예산(ms, 기본 12000)",
      },
      severity: {
        type: "string",
        enum: ["all", "blocker", "warning"],
        description: "반환할 심각도 필터(기본 all)",
      },
      maxFindings: {
        type: "integer",
        minimum: 1,
        maximum: 100,
        description: "반환할 최대 이슈 수(기본 30)",
      },
    },
  },
  run(project: Project, args: Readonly<Record<string, unknown>>): ToolExecResult {
    const autoPlay = args.autoPlay === true;
    const budgetMs = optionalInt(args.autoPlayBudgetMs) ?? 12_000;
    const severity = optionalString(args.severity) ?? "all";
    const maxFindings = Math.max(1, Math.min(optionalInt(args.maxFindings) ?? 30, 100));

    const report = runGameCheck(project, {
      skipAutoPlay: !autoPlay,
      autoPlayBudgetMs: Math.max(1000, Math.min(budgetMs, 60_000)),
    });
    const filtered = report.findings.filter((item) => {
      if (severity === "blocker") return item.severity === "blocker";
      if (severity === "warning") return item.severity === "blocker" || item.severity === "warning";
      return true;
    });
    const autoPlaySummary = report.autoPlay
      ? {
          skipped: report.autoPlay.skipped,
          runs: report.autoPlay.runs.map((run) => ({
            label: run.label,
            ok: run.ok,
            steps: run.steps.length,
            ...(run.failure ? { failure: run.failure } : {}),
          })),
        }
      : undefined;

    return {
      summary: `게임 QA 완료 (${report.ms}ms): 막힘 ${report.counts.blocker} · 경고 ${report.counts.warning} · 참고 ${report.counts.info} (표시 ${Math.min(filtered.length, maxFindings)}/${filtered.length}건)`,
      data: {
        ok: report.counts.blocker === 0,
        ms: report.ms,
        counts: report.counts,
        totalFiltered: filtered.length,
        findings: filtered.slice(0, maxFindings),
        maps: report.maps,
        ...(autoPlaySummary ? { autoPlay: autoPlaySummary } : {}),
      },
    };
  },
};

const CONTROL_ACTIONS = [
  "status",
  "open",
  "configure",
  "hotReset",
  "saveSlot",
  "loadSlot",
  "teleport",
  "startBattle",
  "runEvent",
  "report",
] as const;

const controlTestPlayTool: ToolDefinition = {
  name: "control_test_play",
  description:
    "에디터 테스트 실행(Test Play) 창과 라이브 QA 계측기(window.__oprnQa / __oprnDebug)를 제어한다. " +
    "테스트 창 열기(open — mapId/x/y 또는 troopId 지정 가능), 배속·벽통과·무적·조우OFF·충돌오버레이 설정(configure), " +
    "F5 고속 핫리셋(hotReset), F1~F4 즉시 상태 저장/복원(saveSlot/loadSlot), 텔레포트(teleport), " +
    "트룹 즉시 전투(startBattle), 이벤트 즉시 실행(runEvent), 진단 리포트 수집(report/status)을 수행한다.",
  mode: "read",
  domains: ["system", "event"],
  invalidArgsExample: { action: "configure", speed: 2, noclip: true, collisionOverlay: true },
  parameters: {
    type: "object",
    properties: {
      action: {
        type: "string",
        enum: CONTROL_ACTIONS as unknown as string[],
        description: "수행할 테스트 실행 QA 동작",
      },
      speed: { type: "integer", enum: [1, 2, 4], description: "configure: 실행 배속(1, 2, 4)" },
      noclip: { type: "boolean", description: "configure: 벽·NPC 통과 여부" },
      godMode: { type: "boolean", description: "configure: 무적(HP/MP 자동 회복·지형 피해 무시)" },
      noEncounters: { type: "boolean", description: "configure: 랜덤 인카운터 끄기" },
      collisionOverlay: { type: "boolean", description: "configure: 충돌·이벤트 시각 오버레이 켜기/끄기" },
      slot: { type: "integer", enum: [1, 2, 3, 4], description: "saveSlot/loadSlot: F1~F4 슬롯 번호" },
      mapId: { type: "string", description: "open/teleport: 대상 맵 id" },
      x: { type: "integer", description: "open/teleport: 대상 타일 x" },
      y: { type: "integer", description: "open/teleport: 대상 타일 y" },
      troopId: { type: "string", description: "open/startBattle: 대상 트룹 id" },
      eventId: { type: "string", description: "runEvent: 실행할 이벤트 id" },
    },
    required: ["action"],
  },
  run(_project: Project, args: Readonly<Record<string, unknown>>): ToolExecResult {
    const win = liveQaWindow();
    const action = optionalString(args.action) ?? "status";
    if (!win) {
      return {
        summary: "브라우저 환경이 아니라 라이브 테스트 실행 창을 제어할 수 없습니다. 헤드리스 검증은 run_game_qa · run_scene_test 를 쓰세요.",
        data: { available: false, action },
      };
    }

    if (action === "open") {
      const troopId = optionalString(args.troopId);
      const mapId = optionalString(args.mapId);
      const x = optionalInt(args.x);
      const y = optionalInt(args.y);
      if (troopId) {
        win.dispatchEvent(new CustomEvent("oprn:test-play-window", { detail: { kind: "troop-battle", troopId } }));
        return { summary: `트룹 전투 테스트(${troopId}) 창 열기를 요청했습니다.`, data: { available: true, action, troopId } };
      }
      if (mapId && x !== undefined && y !== undefined) {
        win.dispatchEvent(new CustomEvent("oprn:test-play-window", { detail: { kind: "here", mapId, x, y } }));
        return { summary: `테스트 실행을 ${mapId} (${x},${y})에서 열도록 요청했습니다.`, data: { available: true, action, mapId, x, y } };
      }
      if (mapId) {
        win.dispatchEvent(new CustomEvent("oprn:test-play-window", { detail: { kind: "map", mapId } }));
        return { summary: `테스트 실행을 맵 ${mapId} 기준으로 열도록 요청했습니다.`, data: { available: true, action, mapId } };
      }
      win.dispatchEvent(new CustomEvent("oprn:test-play-window"));
      return { summary: "테스트 실행 창 열기를 요청했습니다.", data: { available: true, action } };
    }

    const qa = win.__oprnQa;
    const debug = win.__oprnDebug;
    if (!qa) {
      return {
        summary: "테스트 실행 창이 열려 있지 않습니다. 먼저 control_test_play { action: 'open' } 으로 테스트 실행을 여세요.",
        data: { available: false, open: false, action },
      };
    }

    switch (action) {
      case "status": {
        const qaState = qa.getState();
        const report = qa.collectReport();
        return {
          summary: `테스트 실행 활성: ${report.mapName}(${report.mapId}) (${report.x},${report.y}) · 배속 ${qaState.speed}× · 부팅 ${qaState.bootElapsedMs ?? "?"}ms · 누락 텍스처 ${report.missingTextureCount}`,
          data: { available: true, open: true, qaState, report },
        };
      }
      case "report": {
        const report = qa.collectReport();
        return {
          summary: `진단 리포트 수집: ${report.mapId}(${report.x},${report.y}), 누락 텍스처 ${report.missingTextureCount}, 안전정지 ${report.safetyStopCount}, 최근 로그 ${report.recentEventLogCount}건`,
          data: { available: true, open: true, report },
        };
      }
      case "configure": {
        const patch: QaControlPatch = {
          ...(args.speed === 1 || args.speed === 2 || args.speed === 4 ? { speed: args.speed as QaSpeedMultiplier } : {}),
          ...(typeof args.noclip === "boolean" ? { noclip: args.noclip } : {}),
          ...(typeof args.godMode === "boolean" ? { godMode: args.godMode } : {}),
          ...(typeof args.noEncounters === "boolean" ? { noEncounters: args.noEncounters } : {}),
          ...(typeof args.collisionOverlay === "boolean" ? { collisionOverlay: args.collisionOverlay } : {}),
        };
        const next = qa.set(patch);
        return {
          summary: `QA 제어 설정 적용: 배속 ${next.speed}× · 벽통과 ${next.noclip ? "ON" : "OFF"} · 무적 ${next.godMode ? "ON" : "OFF"} · 조우OFF ${next.noEncounters ? "ON" : "OFF"} · 충돌오버레이 ${next.collisionOverlay ? "ON" : "OFF"}`,
          data: { available: true, qaState: next },
        };
      }
      case "hotReset": {
        const ok = qa.hotReset();
        const next = qa.getState();
        return {
          summary: ok ? `F5 고속 핫리셋 완료 (${next.bootElapsedMs ?? "?"}ms)` : "핫리셋 핸들러가 준비되지 않았습니다.",
          data: { available: true, ok, qaState: next },
        };
      }
      case "saveSlot": {
        const slot = optionalInt(args.slot);
        if (slot !== 1 && slot !== 2 && slot !== 3 && slot !== 4) {
          return { summary: "slot 은 1~4 중 하나여야 합니다.", data: { available: true, ok: false } };
        }
        const saved = qa.saveSlot(slot as QaSaveSlotIndex);
        return {
          summary: saved ? `상태 슬롯 S${slot} 저장 (${saved.mapName} ${saved.x},${saved.y})` : `슬롯 S${slot} 저장 실패`,
          data: { available: true, ok: Boolean(saved), saved },
        };
      }
      case "loadSlot": {
        const slot = optionalInt(args.slot);
        if (slot !== 1 && slot !== 2 && slot !== 3 && slot !== 4) {
          return { summary: "slot 은 1~4 중 하나여야 합니다.", data: { available: true, ok: false } };
        }
        const ok = qa.loadSlot(slot as QaSaveSlotIndex);
        const next = qa.getState();
        return {
          summary: ok ? `상태 슬롯 S${slot} 즉시 복원 (${next.bootElapsedMs ?? "?"}ms)` : `슬롯 S${slot} 에 저장된 상태가 없습니다.`,
          data: { available: true, ok, qaState: next },
        };
      }
      case "teleport": {
        const mapId = optionalString(args.mapId);
        const x = optionalInt(args.x);
        const y = optionalInt(args.y);
        if (!mapId || x === undefined || y === undefined || !debug) {
          return { summary: "teleport 에는 mapId, x, y 가 필요합니다.", data: { available: true, ok: false } };
        }
        debug.teleport(mapId, x, y);
        return { summary: `플레이어를 ${mapId} (${x},${y})로 이동했습니다.`, data: { available: true, ok: true, mapId, x, y } };
      }
      case "startBattle": {
        const troopId = optionalString(args.troopId);
        if (!troopId) return { summary: "startBattle 에는 troopId 가 필요합니다.", data: { available: true, ok: false } };
        const ok = qa.startBattle(troopId);
        return { summary: ok ? `트룹 전투(${troopId})를 시작했습니다.` : "전투를 시작할 수 없습니다.", data: { available: true, ok, troopId } };
      }
      case "runEvent": {
        const eventId = optionalString(args.eventId);
        if (!eventId) return { summary: "runEvent 에는 eventId 가 필요합니다.", data: { available: true, ok: false } };
        const ok = qa.runEvent(eventId);
        return { summary: ok ? `이벤트(${eventId})를 실행했습니다.` : "이벤트를 실행할 수 없습니다.", data: { available: true, ok, eventId } };
      }
      default:
        return { summary: `알 수 없는 action: ${action}`, data: { available: true, ok: false, action } };
    }
  },
};

export const QA_TOOLS: readonly ToolDefinition[] = [runGameQaTool, controlTestPlayTool];
