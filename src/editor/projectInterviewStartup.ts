import { applyRomanceDefaults, isRomanceInterviewProject } from "@/project/romancePreset";
import { applyBattleMethod, briefRequestsActionCombat, briefRequestsFieldCommand } from "@/project/battleMethod";
import { REALTIME_ACTION_STUDIO_ENABLED } from "../../electron/shared/realtimeAction";
import { store } from "@/project/store";
import { briefOpeningMotive, briefOpeningSequence, isUntouchedDefaultOpening } from "@/project/defaults/defaultOpeningSequence";
import { toast } from "@/util/toast";
import { DEFAULT_DIALOGUE_STYLE_ID, recommendedDialogueStyleForPreset, type DialogueStyleId } from "@/project/dialogueStyles";
import { ensureHighResFullbodyPlayResolution } from "@/project/playResolution";
import { welcomeGenrePresetById, buildWelcomeGenrePresetPrompt, welcomeGenrePresetDisplayText } from "./welcomeGenrePresets";
import { applyPendingAiBootIntent, peekAiAssistantDraft, setPendingAiBootIntent } from "./aiBootIntent";
import { isAssistantEndpointReady, resolveSurfaceAiConfig } from "@/ai/assistantEndpoint";
import { AI_CONNECTION_STATUS_CHANGED_EVENT, getAiConnectionStatus, refreshAiConnectionStatus } from "./panels/aiConnectionStatus";
import { preparePlayableSegmentAssets, seedAuthoringHarnessOnly } from "@/project/playableSegment";
import { prepareProjectInterviewBootAssets } from "./projectInterviewBootPreparation";

let preparing = false;
let queuedKey: string | null = null;
let waitingForConnection = false;
let listening = false;

function watchConnection(): void {
  if (listening || typeof window === "undefined") return;
  listening = true;
  window.addEventListener(AI_CONNECTION_STATUS_CHANGED_EVENT, () => {
    const config = resolveSurfaceAiConfig("chat");
    if (!waitingForConnection || preparing || !isAssistantEndpointReady(config, getAiConnectionStatus(config))) return;
    if (!store.getCurrent().gameDesignBrief?.generationPending
      || JSON.stringify([JSON.stringify(store.getProjectIdentity()), store.getCurrent().gameDesignBrief]) !== queuedKey) {
      waitingForConnection = false;
      return;
    }
    // Rebuild from the current saved brief, never from a project left while connecting.
    queuedKey = null;
    void prepareProjectInterviewStartup().then(() => applyPendingAiBootIntent());
  });
}

/** Resume only from the saved new project, never against the folder being left by menu.ts. */
export async function prepareProjectInterviewStartup(): Promise<void> {
  const brief = store.getCurrent().gameDesignBrief;
  if (preparing || !brief?.generationPending) return;
  const preset = welcomeGenrePresetById(brief.presetId);
  if (!preset) return;
  const scope = JSON.stringify(store.getProjectIdentity());
  const key = JSON.stringify([scope, brief]);
  if (queuedKey === key) return;
  const stillCurrent = (): boolean => JSON.stringify(store.getProjectIdentity()) === scope
    && store.getCurrent().gameDesignBrief?.summary === brief.summary;
  preparing = true;
  watchConnection();
  const useTeamForBrief = Boolean(brief.implementation);
  try {
    // Show the saved request before expensive asset preparation; automatic execution waits
    // for the immutable base and canonical save below. A human draft is never replaced.
    if (peekAiAssistantDraft() === "") {
      setPendingAiBootIntent(buildWelcomeGenrePresetPrompt(preset, brief), {
        autoSend: false, displayText: welcomeGenrePresetDisplayText(preset, brief), ...(useTeamForBrief ? { team: true } : {}),
      });
      applyPendingAiBootIntent();
    }
    await prepareProjectInterviewBootAssets();
    if (!stillCurrent() || !store.getCurrent().gameDesignBrief?.generationPending) return;
    // Keep the durable retry marker until the execution route accepts the request.
    store.update(project => {
      if (briefRequestsFieldCommand(brief) && !project.system.fieldCommand?.enabled) {
        applyBattleMethod(project, "fieldCommand");
      } else if (briefRequestsActionCombat(brief)) {
        if (REALTIME_ACTION_STUDIO_ENABLED) {
          if (!project.system.actionCombat?.enabled) {
            applyBattleMethod(project, "action");
            if (project.maps[project.startMapId]) project.maps[project.startMapId]!.actionCombat = true;
          }
        } else if (!project.system.fieldCommand?.enabled) {
          applyBattleMethod(project, "fieldCommand");
        }
      }
      // 씨앗의 기본 오프닝(왕국·호숫가 그림)이 기획과 어긋나지 않게 기획 문장으로 바꿔 둔다.
      const opening = project.system.opening;
      if (opening && isUntouchedDefaultOpening(opening, project.meta.title)) {
        project.system.opening = briefOpeningSequence(opening, briefOpeningMotive(brief), project.meta.title);
      }
      // 장르에 어울리는 대화창을 코드가 먼저 깐다 — AI 가 기획 톤을 보고 바꿀 수 있지만,
      // 조수가 연결되지 않았거나 잊어도 첫 플레이부터 장르 대화창이 뜬다. 사용자가 이미 고른 값은 그대로 둔다.
      // 인터뷰 장르가 연애일 때만 pixel-cinematic(이후 applyRomanceDefaults 가 전신 베일로 올림)을 쓰고, 다른 장르는 장르별 권장 창을 쓴다.
      if (project.system.dialogueStyle === undefined) {
        const interviewGenre = brief.interview?.genre?.trim().toLowerCase();
        const byInterviewGenre: Partial<Record<string, DialogueStyleId>> = {
          romance: "pixel-cinematic", horror: "float", monster: "handheld",
          jrpg: "retro-blue", fantasy: "retro-blue", adventure: "retro-blue",
          scifi: "terminal", sf: "terminal", eastern: "joseon", joseon: "joseon",
        };
        const dialogueStyle = (interviewGenre ? byInterviewGenre[interviewGenre] : undefined) ?? recommendedDialogueStyleForPreset(brief.presetId);
        if (dialogueStyle !== DEFAULT_DIALOGUE_STYLE_ID) project.system.dialogueStyle = dialogueStyle;
        // 양쪽 전신은 1024×768 무대를 값으로 저장한다 — 작가가 자료집에서 해상도를 바꿀 수 있게(playResolution.ts).
        if (dialogueStyle === "dual-fullbody-veil") ensureHighResFullbodyPlayResolution(project.system);
      }
    }, { scope: "project", label: "새 프로젝트 기획 전달 준비", origin: "system" });
    if (!stillCurrent()) return;
    // 전용 저작 하네스(예: romance-scene 한 장면)만 초안을 심는다. 일반 첫 생성은 구형 2맵 뼈대(기억의 길·숲길·1번 길)를
    // 미리 깔지 않고 빈 프로젝트에서 시작해 v2 청사진 / 첫 MVP 경로가 사용자 기획대로 직접 짓는다.
    await preparePlayableSegmentAssets(store.getCurrent());
    const seeded = seedAuthoringHarnessOnly(store.getCurrent());
    if (seeded) {
      applyRomanceDefaults(seeded);
      store.replace(seeded, { change: { label: "전용 저작 하네스 초안", origin: "system" } });
    } else if (isRomanceInterviewProject(store.getCurrent())) {
      store.update(project => { applyRomanceDefaults(project); }, { scope: "project", label: "연애 기본값", origin: "system" });
    }
    const saved = await store.flush();
    if (saved.kind !== "saved") throw new Error("게임 기획 저장을 확인하지 못했습니다.");
    if (!stillCurrent()) return;
    // A cold boot's synchronous cache is often still `checking`. Join the real auth probe.
    await refreshAiConnectionStatus();
    if (!stillCurrent()) return;
    const config = resolveSurfaceAiConfig("chat");
    const autoSend = isAssistantEndpointReady(config, getAiConnectionStatus(config));
    // 전용 저작 하네스만 팀을 강제한다. 일반 첫 생성은 빈 프로젝트에서 v2 또는 firstMvpRoute 가 장르에 맞게 실행 경로를 정한다.
    // 하네스 시드(seedAuthoringHarnessOnly)가 implementation 을 새로 달 수 있으므로 최종 발행 시점의 preparedBrief 에서 판정한다.
    const preparedBrief = store.getCurrent().gameDesignBrief ?? brief;
    setPendingAiBootIntent(buildWelcomeGenrePresetPrompt(preset, preparedBrief), {
      autoSend, displayText: welcomeGenrePresetDisplayText(preset, preparedBrief), ...(preparedBrief.implementation ? { team: true } : {}),
    });
    queuedKey = JSON.stringify([scope, store.getCurrent().gameDesignBrief]);
    waitingForConnection = !autoSend;
    if (!autoSend) toast("게임 기획을 저장했습니다. AI가 연결되면 조수가 첫 제작을 자동으로 시작합니다.", "info");
  } catch {
    if (stillCurrent()) {
      store.update(project => {
        if (project.gameDesignBrief) project.gameDesignBrief.generationPending = true;
      }, { scope: "project", label: "게임 기획 전달 대기 유지", origin: "system" });
      toast("게임 기획을 전달하지 못했습니다. 저장 연결을 확인한 뒤 프로젝트 메뉴의 ‘게임 기획’을 열어 주세요.", "error");
    }
  } finally { preparing = false; }
}
