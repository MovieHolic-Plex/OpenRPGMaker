import type Phaser from "phaser";

/**
 * 실행 중인 씬에 이미지 텍스처를 **한 번만** 실어 주는 로더.
 *
 * 왜 필요한가: `preload` 는 부팅 때 한 번뿐이고(`loadBundledAssets`), 프로젝트가 참조하는
 * 그림을 전부 미리 실을 수는 없다. `scene.load.image` 에 같은 키를 두 번 넣으면 로더가
 * 거부하므로, 진행 중인 약속을 **씬별로** 들고 있다가 같은 키의 두 번째 요청에는 그 약속을
 * 돌려준다(씬마다 따로 두는 이유: 전역 맵이면 A 씬의 로드 결과를 B 씬이 받는다).
 */
type SceneImageHost = {
  readonly textures: Pick<Phaser.Textures.TextureManager, "exists">;
  readonly load: Pick<Phaser.Loader.LoaderPlugin, "image" | "once" | "off" | "on" | "start" | "isLoading">;
  readonly sys?: {
    readonly isActive?: () => boolean;
    readonly settings?: { readonly status?: number };
    readonly game?: unknown;
  };
};

type QueuedImageRequest = {
  readonly textureKey: string;
  readonly url: string;
  readonly attempt: number;
  readonly maxRetries: number;
  readonly resolve: (key: string | undefined) => void;
};

type DeferredLoaderQueue = {
  waiting: boolean;
  startScheduled: boolean;
  pendingStartCount: number;
  readonly attached: Set<() => void>;
  readonly items: QueuedImageRequest[];
};

const DEFAULT_IMAGE_RETRIES = 2;
const RETRY_BASE_DELAY_MS = 300;
/** Phaser.Scenes.SHUTDOWN (8), DESTROYED (9). CREATING(4)·RUNNING(5)·PAUSED(6) 은 허용한다. */
const SCENE_STATUS_SHUTDOWN = 8;
const pendingLoads = new WeakMap<object, Map<string, Promise<string | undefined>>>();
const deferredQueues = new WeakMap<object, DeferredLoaderQueue>();

function isRetryableImageUrl(url: string): boolean {
  return url.length > 0 && !url.startsWith("data:") && !url.startsWith("blob:");
}

function sceneStillAlive(scene: SceneImageHost): boolean {
  const sys = scene.sys;
  if (!sys) return true;
  if ((sys.game as { readonly pendingDestroy?: boolean } | undefined)?.pendingDestroy) return false;
  const status = sys.settings?.status;
  if (typeof status === "number") return status < SCENE_STATUS_SHUTDOWN;
  return sys.isActive ? sys.isActive() : true;
}

function getLoaderQueue(scene: SceneImageHost): DeferredLoaderQueue {
  let queue = deferredQueues.get(scene);
  if (!queue) {
    queue = { waiting: false, startScheduled: false, pendingStartCount: 0, attached: new Set(), items: [] };
    deferredQueues.set(scene, queue);
  }
  return queue;
}

function discardSceneQueue(scene: SceneImageHost, inFlight: Map<string, Promise<string | undefined>>): void {
  const queue = deferredQueues.get(scene);
  deferredQueues.delete(scene);
  if (!queue) return;
  for (const abort of [...queue.attached]) abort();
  for (const item of queue.items.splice(0, queue.items.length)) {
    inFlight.delete(item.textureKey);
    item.resolve(undefined);
  }
}

function attachAndEnqueueImage(
  scene: SceneImageHost,
  inFlight: Map<string, Promise<string | undefined>>,
  request: QueuedImageRequest,
): boolean {
  if (!sceneStillAlive(scene)) {
    discardSceneQueue(scene, inFlight);
    inFlight.delete(request.textureKey);
    request.resolve(undefined);
    return false;
  }
  if (scene.textures.exists(request.textureKey)) {
    inFlight.delete(request.textureKey);
    request.resolve(request.textureKey);
    return false;
  }
  const queue = getLoaderQueue(scene);
  const finish = (): void => {
    scene.load.off(`filecomplete-image-${request.textureKey}`, onComplete);
    scene.load.off("loaderror", onError);
    queue.attached.delete(abortPending);
    if (queue.pendingStartCount > 0) queue.pendingStartCount -= 1;
  };
  const abortPending = (): void => {
    finish();
    inFlight.delete(request.textureKey);
    request.resolve(undefined);
  };
  const onComplete = (): void => {
    finish();
    inFlight.delete(request.textureKey);
    request.resolve(request.textureKey);
  };
  const onError = (file: { readonly key?: string }): void => {
    if (file.key !== request.textureKey) return;
    finish();
    if (request.attempt < request.maxRetries && isRetryableImageUrl(request.url) && sceneStillAlive(scene)) {
      const nextAttempt = request.attempt + 1;
      const delayMs = RETRY_BASE_DELAY_MS * nextAttempt;
      setTimeout(() => {
        startOrDeferImageRequest(scene, inFlight, { ...request, attempt: nextAttempt });
      }, delayMs);
      return;
    }
    inFlight.delete(request.textureKey);
    request.resolve(undefined);
  };
  queue.attached.add(abortPending);
  scene.load.once(`filecomplete-image-${request.textureKey}`, onComplete);
  scene.load.on("loaderror", onError);
  scene.load.image(request.textureKey, request.url);
  queue.pendingStartCount += 1;
  return true;
}

function scheduleBatchStart(scene: SceneImageHost, inFlight: Map<string, Promise<string | undefined>>): void {
  const queue = getLoaderQueue(scene);
  if (queue.startScheduled) return;
  queue.startScheduled = true;
  queueMicrotask(() => {
    queue.startScheduled = false;
    if (!sceneStillAlive(scene)) {
      discardSceneQueue(scene, inFlight);
      return;
    }
    if (queue.pendingStartCount === 0) return;
    if (typeof scene.load.isLoading !== "function" || !scene.load.isLoading()) {
      scene.load.start();
    }
  });
}

function startOrDeferImageRequest(
  scene: SceneImageHost,
  inFlight: Map<string, Promise<string | undefined>>,
  request: QueuedImageRequest,
): void {
  if (!sceneStillAlive(scene)) {
    discardSceneQueue(scene, inFlight);
    inFlight.delete(request.textureKey);
    request.resolve(undefined);
    return;
  }
  if (scene.textures.exists(request.textureKey)) {
    inFlight.delete(request.textureKey);
    request.resolve(request.textureKey);
    return;
  }
  // Phaser LoaderPlugin 은 LOADING/PROCESSING 중에 넣은 파일이 loadComplete() 의 list.clear() 로
  // 증발하거나 start() 가 무시될 수 있다. 진행 중인 배치가 끝난 직후 한 배치로 묶어 시작한다.
  if (typeof scene.load.isLoading === "function" && scene.load.isLoading()) {
    const queue = getLoaderQueue(scene);
    queue.items.push(request);
    if (!queue.waiting) {
      queue.waiting = true;
      scene.load.once("complete", () => {
        queue.waiting = false;
        if (!sceneStillAlive(scene)) {
          discardSceneQueue(scene, inFlight);
          return;
        }
        const batch = queue.items.splice(0, queue.items.length);
        if (batch.length === 0) return;
        let queuedAny = false;
        for (const item of batch) {
          if (attachAndEnqueueImage(scene, inFlight, item)) queuedAny = true;
        }
        if (queuedAny && (typeof scene.load.isLoading !== "function" || !scene.load.isLoading())) {
          scene.load.start();
        }
      });
    }
    return;
  }

  // 같은 동기 루프에서 들어온 여러 이미지 요청을 한 배치에 모아 병렬 다운로드하도록 마이크로태스크에서 1회 시작한다.
  if (attachAndEnqueueImage(scene, inFlight, request)) {
    scheduleBatchStart(scene, inFlight);
  }
}

/** 성공하면 그 텍스처 키를, 로드 실패면 `undefined` 를 돌려준다(예외를 던지지 않는다). */
export function ensureSceneImageTexture(
  scene: SceneImageHost,
  textureKey: string,
  url: string,
  options?: { readonly retries?: number },
): Promise<string | undefined> {
  if (scene.textures.exists(textureKey)) return Promise.resolve(textureKey);
  if (!sceneStillAlive(scene)) return Promise.resolve(undefined);
  const inFlight = pendingLoads.get(scene) ?? new Map<string, Promise<string | undefined>>();
  pendingLoads.set(scene, inFlight);
  const existing = inFlight.get(textureKey);
  if (existing) return existing;

  const maxRetries = Math.max(0, options?.retries ?? (isRetryableImageUrl(url) ? DEFAULT_IMAGE_RETRIES : 0));
  let resolvePromise!: (key: string | undefined) => void;
  const promise = new Promise<string | undefined>((resolve) => {
    resolvePromise = resolve;
  });
  // 동기 완료 경로가 inFlight.delete 를 실행하기 전에 반드시 먼저 등록한다(종료된 실패 캐시 잔류 방지).
  inFlight.set(textureKey, promise);
  startOrDeferImageRequest(scene, inFlight, {
    textureKey,
    url,
    attempt: 0,
    maxRetries,
    resolve: resolvePromise,
  });
  return promise;
}
