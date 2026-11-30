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
  readonly sys?: { readonly isActive?: () => boolean };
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
  readonly items: QueuedImageRequest[];
};

const DEFAULT_IMAGE_RETRIES = 2;
const RETRY_BASE_DELAY_MS = 300;
const pendingLoads = new WeakMap<object, Map<string, Promise<string | undefined>>>();
const deferredQueues = new WeakMap<object, DeferredLoaderQueue>();

function isRetryableImageUrl(url: string): boolean {
  return url.length > 0 && !url.startsWith("data:") && !url.startsWith("blob:");
}

function sceneStillAlive(scene: SceneImageHost): boolean {
  return scene.sys?.isActive ? scene.sys.isActive() : true;
}

function startOrDeferImageRequest(
  scene: SceneImageHost,
  inFlight: Map<string, Promise<string | undefined>>,
  request: QueuedImageRequest,
): void {
  if (!sceneStillAlive(scene)) {
    deferredQueues.delete(scene);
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
  // 증발하거나 start() 가 무시될 수 있다. 진행 중인 배치가 끝난 직후 새 배치로 안전하게 시작한다.
  if (typeof scene.load.isLoading === "function" && scene.load.isLoading()) {
    let queue = deferredQueues.get(scene);
    if (!queue) {
      queue = { waiting: false, items: [] };
      deferredQueues.set(scene, queue);
    }
    queue.items.push(request);
    if (!queue.waiting) {
      queue.waiting = true;
      scene.load.once("complete", () => {
        queue!.waiting = false;
        const batch = queue!.items.splice(0, queue!.items.length);
        if (batch.length === 0) return;
        for (const item of batch) {
          startOrDeferImageRequest(scene, inFlight, item);
        }
      });
    }
    return;
  }

  const finish = (): void => {
    scene.load.off(`filecomplete-image-${request.textureKey}`, onComplete);
    scene.load.off("loaderror", onError);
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
  scene.load.once(`filecomplete-image-${request.textureKey}`, onComplete);
  scene.load.on("loaderror", onError);
  scene.load.image(request.textureKey, request.url);
  if (typeof scene.load.isLoading !== "function" || !scene.load.isLoading()) scene.load.start();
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
