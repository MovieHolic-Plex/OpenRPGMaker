import { applyNewProjectTitle, createNewProjectSeed } from "./genrePacks";
import { newProjectChoiceById, type NewProjectChoiceId } from "./newProjectChoices";
import { DEFAULT_START_SCREEN_SIZE, START_EXAMPLE_DETAILS, projectStartMode, resolveStartViewProfile, type ProjectStartMode, type ProjectStartScreenSize } from "@/start/projectStart";
import { grandfatherGenreLockViolations } from "@/project/genreLock";
import type { Project } from "@/project/types";

/** Existing authored village and playable-segment tools own all tile placement. */
export async function createProjectStartSeed(choiceId: NewProjectChoiceId | null, title: string, mode?: ProjectStartMode, size: ProjectStartScreenSize = DEFAULT_START_SCREEN_SIZE): Promise<Project> {
  const choice = choiceId ? newProjectChoiceById(choiceId) : undefined;
  if (choiceId && !choice) throw new Error("선택한 시작 장르를 찾을 수 없습니다.");
  const startMode = projectStartMode(choiceId, mode);
  let project = createNewProjectSeed(choice?.packId ?? null, title);
  if (startMode === "example") {
    if (!choiceId || !START_EXAMPLE_DETAILS[choiceId]) throw new Error("이 장르에는 시작 예제가 없습니다.");
    const { createStarterMap, singleNodeTree } = await import("@/project/defaults/defaultMaps");
    const { createBeodeulStarterMap, STARTER_SEED } = await import("@/editor/content/beodeulStarterMap");
    // 새 프로젝트 기본(버들항) 마을. 버들항이 없는 옛 번들이면 합본 마을 예제로 물러난다.
    // 예제의 마을도 제목마다 다르다 — 시드를 제목에서 뽑는다(늘 seed 7 이면 장르가 달라도 같은 마을이었다). 판정을 못 넘으면 옛 시드로 물러난다.
    const { planStart, startSeedText } = await import("@/project/startVariety");
    const { preparePlayableSegmentAssets, withVerifiedPlayableSegment } = await import("@/project/playableSegment");
    const seeds = [planStart({ seedText: startSeedText(undefined, title) }).seed, STARTER_SEED];
    let playable: Project | null = null;
    // 1순위: 빈 시작 맵 + 뼈대 — 뼈대가 제목에서 뽑은 구상(강가·포구 × 길가·흩어진·물가 띠 × 지형)으로 마을을 짓는다. 몬스터 칩셋 시작 맵은 마을을 못 지으니 건너뛴다.
    if (choice?.packId !== "monster-collect") {
      await preparePlayableSegmentAssets(project);
      const planned = withVerifiedPlayableSegment(structuredClone(project));
      const built = planned?.maps[planned.startMapId];
      if (planned && built && built.width > 20) {
        built.name = choice?.label ?? built.name;
        playable = planned;
      }
    }
    for (const seed of playable ? [] : seeds) {
      const starter = createBeodeulStarterMap(project, choice?.label, seed) ?? { map: createStarterMap(), startPos: { x: 15, y: 16 } };
      const map = starter.map;
      map.name = choice?.label ?? map.name;
      const candidate = structuredClone(project);
      candidate.maps = { [map.id]: map };
      candidate.mapTree = singleNodeTree(map.id);
      candidate.startMapId = map.id;
      candidate.startPos = { ...starter.startPos };
      playable = withVerifiedPlayableSegment(candidate);
      if (playable) break;
    }
    if (!playable) throw new Error("시작 예제를 준비하지 못했습니다. 다시 시도해 주세요.");
    project = playable;
    // 몬스터 수집 시작 예제는 마을·길 뼈대(버들항 전용 도로 도구) 때문에 버들항 맵 위에 선다 — 장르 잠금은 이미 켜졌으니 그 맵을 「잠금 이전부터 있던 맵」으로 적어 둔다(안 하면 첫 화면부터 위반 맵으로 보고된다).
    grandfatherGenreLockViolations(project);
    // The example opens on its actual map; its first Test Play does not require watching an unrelated opening.
    project.system.opening = { ...project.system.opening!, enabled: false };
    project.flags.starterExample = true;
  }
  applyProjectStartOptions(project, size, choice?.packId);
  return project;
}

function applyProjectStartOptions(
  project: Project,
  size: ProjectStartScreenSize,
  packId?: import("@/project/genrePackId").GenrePackId | null,
): void {
  if (size === "classic" && packId !== "monster-collect") {
    delete project.system.playResolution;
    delete project.system.cameraZoom;
    return;
  }
  const viewProfile = resolveStartViewProfile(packId, size);
  if (viewProfile) {
    project.system.playResolution = { ...viewProfile.resolution };
    if (viewProfile.cameraZoom !== undefined) project.system.cameraZoom = viewProfile.cameraZoom;
    if (viewProfile.smallMapFill) project.system.smallMapFill = true;
  }
}

/**
 * 장르 없는 «빈 프로젝트» 씨앗을 이미 있는 빈 시작 프로젝트 위에 제자리로 얹는다 — `createProjectStartSeed(null, title, "blank", size)` 와
 * 같은 내용(제목·오프닝·타이틀 제목·화면 크기)이다. 새 폴더의 편집기 로드가 이미 빈 시작 프로젝트(createStarterBlankProject)를
 * 지었으므로, 같은 것을 한 벌 더 짓고 통째로 갈아 끼우지 않는다(2026-11-26 실측: 데스크톱 부팅에서 다시 짓기 1.3s + 교체 0.9s).
 */
export function applyBlankProjectStart(project: Project, title: string, size: ProjectStartScreenSize = DEFAULT_START_SCREEN_SIZE): void {
  applyNewProjectTitle(project, title);
  applyProjectStartOptions(project, size, null);
}
