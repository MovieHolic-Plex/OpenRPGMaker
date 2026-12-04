// 편집기 다이얼로그가 쓰는 그림 카탈로그를 유휴 시간에 미리 만들어 둔다.
//
// 문제(실측): NPC 그래픽 피커를 열면 캐릭셋 썸네일이 2.6초에 걸쳐 한 줄씩 채워졌다. 비용은
// 네트워크가 아니라 **투명색 처리 파이프라인**이다 — `applyCharsetFrameCrop` 은 모든 캐릭셋을
// `transparentColorKeyDataUrl` 에 통과시킨다(PNG 로드 → 캔버스 → 픽셀 색키 → toDataURL).
// 그 결과는 경로별로 세션 캐시에 남으므로, 유휴 시간에 같은 함수를 먼저 돌려 두면 다이얼로그는
// 캐시 히트로 즉시 채워진다. dev 서버가 public/ 을 `Cache-Control: no-cache` 로 내보내
// HTTP 캐시만 노린 워밍은 실측에서 200 재요청으로 되돌아왔다(17장/2.1초) — 그래서 JS 캐시를
// 노린다. 색키를 타지 않는 낱장 얼굴·아이콘·칩셋은 그림만 미리 받아 둔다.
//
// 무엇을 안 받는가: 몬스터/전투 스킨 아트(40MB+)와 업로드 dataUrl 은 제외한다. 앞의 것은
// 워밍 이득보다 대역폭 손해가 크고, 뒤의 것은 이미 메모리에 있다.

import { BUNDLED_EASYRPG_CHIPSET_ASSETS } from "@/assets/bundled";
import { CC0_ICON_ASSETS } from "@/assets/cc0IconAssets";
import { CHARSET_ASSETS } from "@/assets/charsetCatalog";
import { AUTHORABLE_FACESET_FACE_ASSETS } from "@/assets/facesetFaceAssets";
import {
  imageWarmSupported,
  normalizeWarmUrl,
  runImageWarmTask,
  warmImageUrls,
} from "@/assets/imageWarmQueue";
import { transparentColorKeyDataUrl } from "@/assets/transparentColorKeyBackground";
import { isMapGestureActive } from "@/editor/mapGestureState";
import { yieldToTask } from "@/util/yieldToTask";

export type EditorWarmupTier = "picker" | "library";

// 배경 색키 워밍은 동시 4장씩 돌면 부팅 직후 채팅 입력 중 getImageData 4연타(220ms LongTask)를 만든다.
// 배경 경로는 1장씩 순차 + 사용자 타이핑 유휴 가드로 돌고, 피커를 직접 연 demand 경로만 즉시 병렬 처리한다.
const BACKGROUND_CONCURRENCY = 1;
const DEMAND_CONCURRENCY = 6;
const IDLE_FALLBACK_MS = 800;
const IDLE_TIMEOUT_MS = 3_000;
const TYPING_QUIET_MS = 2_500;

const tierWarms = new Map<EditorWarmupTier, Promise<void>>();
let backgroundScheduled = false;
let backgroundGeneration = 0;
let lastTextInputActivityAt = 0;
let detachInputActivityWatch: (() => void) | null = null;

function nowPerf(): number {
  return typeof performance !== "undefined" ? performance.now() : Date.now();
}

function isTextInputElement(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  const tag = target.tagName;
  return tag === "TEXTAREA" || tag === "INPUT" || target.isContentEditable;
}

function attachBackgroundInputWatch(): void {
  if (detachInputActivityWatch || typeof document === "undefined" || typeof document.addEventListener !== "function") return;
  const onActivity = (event: Event): void => {
    if (event.type === "pointermove") {
      const now = nowPerf();
      if (now - lastTextInputActivityAt >= 400) lastTextInputActivityAt = now;
      return;
    }
    if (event.type === "pointerdown" || isTextInputElement(event.target)) lastTextInputActivityAt = nowPerf();
  };
  document.addEventListener("keydown", onActivity, { capture: true, passive: true });
  document.addEventListener("input", onActivity, { capture: true, passive: true });
  document.addEventListener("pointerdown", onActivity, { capture: true, passive: true });
  document.addEventListener("pointermove", onActivity, { capture: true, passive: true });
  detachInputActivityWatch = () => {
    if (typeof document !== "undefined" && typeof document.removeEventListener === "function") {
      document.removeEventListener("keydown", onActivity, { capture: true });
      document.removeEventListener("input", onActivity, { capture: true });
      document.removeEventListener("pointerdown", onActivity, { capture: true });
      document.removeEventListener("pointermove", onActivity, { capture: true });
    }
    detachInputActivityWatch = null;
  };
}

function waitForTextInputQuiet(generation: number): Promise<void> {
  if (generation !== backgroundGeneration) return Promise.resolve();
  if (isMapGestureActive()) {
    lastTextInputActivityAt = nowPerf();
  }
  const elapsed = lastTextInputActivityAt > 0 ? nowPerf() - lastTextInputActivityAt : TYPING_QUIET_MS;
  if (elapsed >= TYPING_QUIET_MS && !isMapGestureActive()) return Promise.resolve();
  const remaining = Math.max(80, Math.ceil(TYPING_QUIET_MS - elapsed));
  return new Promise((resolve) => {
    setTimeout(() => {
      if (generation !== backgroundGeneration) { resolve(); return; }
      void waitForTextInputQuiet(generation).then(resolve);
    }, remaining);
  });
}

export function editorWarmupUrls(tier: EditorWarmupTier): readonly string[] {
  const paths = tier === "picker" ? pickerCatalogPaths() : libraryCatalogPaths();
  return [...new Set(paths.map(normalizeWarmUrl))];
}

// 색키 처리를 미리 돌려 둘 캐릭셋 경로. 피커가 넘기는 경로 문자열과 **글자 그대로** 같아야
// 한다 — transparentColorKeyDataUrl 캐시 키가 경로 문자열이기 때문이다.
export function editorWarmupColorKeyPaths(): readonly string[] {
  return [...new Set(CHARSET_ASSETS.map((asset) => asset.path))];
}

// 편집기 부팅 직후 호출한다. 유휴 콜백으로 미루므로 첫 페인트와 경쟁하지 않는다.
//
// 부팅 배경 워밍은 **캐릭셋 색키 21장만** 한다(2026-09-30 렉 실측, G). 예전에는 picker tier 전체
// (낱장 얼굴 1216장 7.3MB + 칩셋 13장 ≈11MB) 와 CC0 아이콘 282장을 부팅 뒤 ~45초 동안 걸어,
// 프로젝트 배경 작업(digest·clone·diff, 부팅 후 ~20초)과 겹쳐 네트워크·GC·재검증(`no-cache`) 을
// 경쟁시켰다. 얼굴/칩셋/아이콘은 이벤트 편집기 모달이 `warmEditorPickerAssets()` 로 앞당기거나
// 피커가 열릴 때 필요한 만큼만 받는다. 색키만 부팅에 남기는 이유는 CPU 비용(PNG→캔버스→픽셀 루프)이
// 다이얼로그 첫 프레임을 막던 진짜 병목이기 때문이다.
export function scheduleEditorAssetWarmup(): void {
  if (backgroundScheduled) return;
  backgroundScheduled = true;
  if (!imageWarmSupported() || prefersReducedData()) return;
  const generation = backgroundGeneration;
  attachBackgroundInputWatch();
  onIdle(() => {
    if (generation !== backgroundGeneration) return;
    void warmColorKeyPaths(editorWarmupColorKeyPaths(), BACKGROUND_CONCURRENCY, { background: true, generation })
      .finally(() => {
        if (generation === backgroundGeneration) detachInputActivityWatch?.();
      });
  });
}

// 피커를 여는 상호작용(이벤트 편집기 열기 등) 직후 호출한다. 배경 워밍과 in-flight 를 공유한다.
export function warmEditorPickerAssets(): Promise<void> {
  return warmTier("picker", DEMAND_CONCURRENCY);
}

export function resetEditorAssetWarmup(): void {
  backgroundGeneration += 1;
  lastTextInputActivityAt = 0;
  detachInputActivityWatch?.();
  tierWarms.clear();
  backgroundScheduled = false;
}

function warmTier(tier: EditorWarmupTier, concurrency: number): Promise<void> {
  const existing = tierWarms.get(tier);
  if (existing !== undefined) return existing;
  const warm = tier === "picker"
    ? warmPickerTier(concurrency)
    : warmImageUrls(editorWarmupUrls(tier), { concurrency, priority: "low" });
  tierWarms.set(tier, warm);
  return warm;
}

async function warmPickerTier(concurrency: number): Promise<void> {
  await Promise.all([
    warmColorKeyPaths(editorWarmupColorKeyPaths(), concurrency),
    warmImageUrls(editorWarmupUrls("picker"), { concurrency, priority: "low" }),
  ]);
}

// 색키 처리는 캔버스 픽셀 루프 + PNG 재인코딩이라 CPU 를 쓴다 — 동시 처리 수를 묶어
// 편집기 입력이 끊기지 않게 한다.
async function warmColorKeyPaths(
  paths: readonly string[],
  concurrency: number,
  options?: { readonly background?: boolean; readonly generation?: number },
): Promise<void> {
  const queue = [...paths];
  const isBackground = options?.background === true;
  const generation = options?.generation ?? backgroundGeneration;
  const workers = Array.from({ length: Math.min(concurrency, queue.length) }, async () => {
    for (;;) {
      if (isBackground && generation !== backgroundGeneration) return;
      const next = queue.shift();
      if (next === undefined) return;
      if (isBackground) {
        await waitForTextInputQuiet(generation);
        if (generation !== backgroundGeneration) return;
      }
      try {
        await runImageWarmTask(async () => {
          await transparentColorKeyDataUrl(next);
        });
      } catch {
        // 워밍 실패는 무해하다 — 피커가 열릴 때 같은 경로로 다시 시도하고 폴백도 있다.
      }
      if (isBackground) await yieldToTask();
    }
  });
  await Promise.all(workers);
}

function pickerCatalogPaths(): readonly string[] {
  return [
    ...AUTHORABLE_FACESET_FACE_ASSETS.map((face) => face.path),
    ...BUNDLED_EASYRPG_CHIPSET_ASSETS.map((asset) => asset.path),
  ];
}

function libraryCatalogPaths(): readonly string[] {
  return CC0_ICON_ASSETS.map((asset) => asset.path);
}

type DataSaverConnection = {
  readonly saveData?: boolean;
  readonly effectiveType?: string;
};

// 데이터 절약 모드/2G 에서는 배경 워밍이 사용자가 요청한 트래픽을 밀어낸다.
function prefersReducedData(): boolean {
  if (typeof navigator === "undefined") return false;
  const connection = (navigator as Navigator & { connection?: DataSaverConnection }).connection;
  if (connection === undefined) return false;
  if (connection.saveData === true) return true;
  return connection.effectiveType === "slow-2g" || connection.effectiveType === "2g";
}

type IdleScheduler = (callback: () => void, options?: { readonly timeout: number }) => unknown;

function onIdle(run: () => void): void {
  const idle = (globalThis as { requestIdleCallback?: IdleScheduler }).requestIdleCallback;
  if (typeof idle === "function") {
    idle(run, { timeout: IDLE_TIMEOUT_MS });
    return;
  }
  globalThis.setTimeout(run, IDLE_FALLBACK_MS);
}
