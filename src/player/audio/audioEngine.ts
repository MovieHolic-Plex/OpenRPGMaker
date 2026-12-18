import { AtmosphereAudio } from "./atmosphereAudio";
// player/audio/audioEngine.ts
// 실제 재생 엔진(브라우저 전용). HTMLAudioElement 기반.
// - BGM/BGS: 루프 재생, 트랙 교체 시 크로스페이드, 정지 시 페이드아웃.
// - ME/SE: 원샷 재생(동시 다중 허용).
// - 볼륨: BGM 그룹 / SE 그룹 분리.
// - 자동재생 정책: unlock(첫 사용자 입력) 전 요청은 큐잉 후 방출.
// 순수 로직(큐/페이드/리소스 해석)은 audioQueue/fade/audioResources 에 분리돼 단위 테스트된다.

import type { AudioChannel, AudioCommandState } from "@/project/session";
import { authoredTrackGain, clampVolume, computeFadeVolume, duckGainAt, isFadeComplete } from "./fade";
import {
  createAudioQueueState,
  requestAudio,
  unlockQueue,
  clearPending,
  type AudioQueueState,
  type AudioRequest,
} from "./audioQueue";
import { isLoopingChannel, volumeGroupForChannel, type AudioVolumeGroup } from "./audioResources";

import { WeatherAudio } from "./weatherAudio";
import { canUseGaplessLoop, GaplessLoopAudio, type GaplessLoopPoints } from "./gaplessLoop";
import { ASTRA_OST_LOOP_POINTS } from "@/assets/astraOstAssets";
import { preloadedAudioUrl } from "@/player/preloadedAudio";
import { setBattleSfxContextProvider, setBattleSfxVolume, unlockBattleSfx } from "@/player/battleSfx";
import { listAudioFailures, mediaErrorReason, recordAudioFailure, type AudioFailure } from "./audioFailureLog";

const DEFAULT_FADE_MS = 600;
const FADE_TICK_MS = 40;
// HTMLMediaElement.playbackRate 는 이론상 제한이 없지만 브라우저가 실제로 소리를 내는 범위는
// 대략 0.25~4 다. 그 밖의 값은 무음이 되어 "고장"으로 보이므로 여기서 클램프한다.
const MIN_PLAYBACK_RATE = 0.25;
const MAX_PLAYBACK_RATE = 4;
// iOS Safari 는 touchstart/pointerdown 을 사용자 활성화로 치지 않는다 — 손을 뗄 때(touchend/pointerup/click)가 진짜 언락이다.
const UNLOCK_EVENTS: readonly string[] = ["pointerdown", "pointerup", "keydown", "touchstart", "touchend", "click"];

// 요청 단위 재생 옵션. 전부 선택적이므로 기존 호출부(playAudioCommand 등)는 그대로 동작한다.
export interface AudioPlayOptions {
  /** Per-track multiplier, 0..1; never changes the user mixer. */
  readonly gain?: number;
  // 이 요청의 페이드인 길이(ms). 생략 시 DEFAULT_FADE_MS.
  readonly fadeInMs?: number;
  // 재생 속도(템포). 지정하면 이 요청이 실제 재생될 때 적용된다.
  readonly playbackRate?: number;
  // 스테레오 밸런스(-1 왼쪽 … 1 오른쪽). 지정하면 이 요청이 실제 재생될 때 적용된다.
  readonly pan?: number;
  /**
   * 위치음(발소리 등): pan 을 이 소리에만 쓰고 엔진의 밸런스 값으로 남기지 않는다.
   * 생략하면 예전처럼 pan 이 이후 재생의 기본 밸런스가 된다(명령 「밸런스」 계약).
   */
  readonly positional?: boolean;
  /** 재생을 시작할 오프셋(초). 전투 후 필드 BGM 이어서 재생 등에 쓴다. */
  readonly startAtSec?: number;
  /** Gapless 루프 시작점(초). 생략 시 ASTRA_OST_LOOP_POINTS 카탈로그를 자동 조회한다. */
  readonly loopStartSec?: number;
  /** Gapless 루프 끝점(초). 생략 시 트랙 끝까지. */
  readonly loopEndSec?: number;
}

interface LoopPlayMeta {
  readonly startAtSec?: number;
  readonly loopStartSec?: number;
  readonly loopEndSec?: number;
}

// 브라우저 QA 가 읽는 현재 적용값 스냅숏.
export interface AudioStateSnapshot {
  readonly volume: Record<AudioVolumeGroup, number>;
  readonly playbackRate: number;
  readonly pan: number;
  readonly fadeInMs: number;
  /** 재생 실패 기록(최근 것이 뒤). 성공만 있으면 빈 배열. */
  readonly failures: AudioFailure[];
}

/** 트랙이 쥔 재생기. 환경음(BGS) 루프는 틈 없는 WebAudio 재생기(gaplessLoop.ts), 나머지는 <audio>. */
type TrackAudio = HTMLAudioElement | GaplessLoopAudio;

interface ManagedTrack {
  channel: AudioChannel;
  resourceId: string;
  readonly audio: TrackAudio;
  fadeTimer: number | null;
  gain: number;
  // Fade envelope is independent of mixer/gain, including when either is zero.
  fadeLevel: number;
}

// 값 클램프(NaN 은 기본값으로).
function clampNumber(value: number, min: number, max: number, fallback: number): number {
  if (!Number.isFinite(value)) return fallback;
  if (value < min) return min;
  if (value > max) return max;
  return value;
}

// 페이드 진행 상태(경과 계산용). performance.now 미가용 환경 대비 Date.now 폴백.
function nowMs(): number {
  if (typeof performance !== "undefined" && typeof performance.now === "function") {
    return performance.now();
  }
  return Date.now();
}

export class AudioEngine {
  readonly weather = new WeatherAudio(() => this.sharedAudioContext());
  readonly atmosphere = new AtmosphereAudio(() => this.sharedAudioContext());
  private queue: AudioQueueState = createAudioQueueState();
  private readonly loopTracks: Map<AudioChannel, ManagedTrack> = new Map();
  private readonly oneShots: Set<ManagedTrack> = new Set();
  private readonly fadingTracks: Set<ManagedTrack> = new Set();
  /** 숨어 있는 동안의 고리(심장 고동 — interaction.heldSe). 채널 고리(BGM·BGS)와 따로 돌아 그 둘을 끊지 않는다. */
  private heldLoop: ManagedTrack | null = null;
  private volumes: Record<AudioVolumeGroup, number> = { bgm: 0.7, se: 0.8 };
  // 효과음 덕킹(BGM 그룹에만 곱한다). 전투 효과음은 Web Audio 로 곧장 나가서 이 엔진의 SE 그룹을 거치지 않는다 —
  // 최근 마스터링된 BGM(평균 -14dB) 위에서 RTP 효과음(평균 -20dB 안팎)이 묻혀 「전투에 효과음이 없다」로 들렸다(2026-10-30 실측).
  private bgmDuck = 1;
  private duckLow = 1;
  private duckUntil = 0;
  private duckTimer: number | null = null;
  private playbackRate = 1;
  private pan = 0;
  private fadeInMs = DEFAULT_FADE_MS;
  private unlockInstalled = false;
  private unlockRequested = false;
  private readonly blockedTracks = new Set<ManagedTrack>();
  private readonly mediaCleanup = new WeakMap<TrackAudio, () => void>();
  private readonly requestMeta = new WeakMap<AudioRequest, LoopPlayMeta>();
  private readonly warnedMissing: Set<string> = new Set();
  // WebAudio 팬 그래프는 **지연 생성**한다: pan 이 0 이 아닌 요청이 처음 올 때만 만든다.
  // AudioContext 가 없거나 createMediaElementSource 가 던지는 환경(jsdom/happy-dom)에서는
  // 조용히 건너뛰고 값만 보관한다.
  private audioContext: AudioContext | null = null;
  private webAudioUnavailable = false;
  private readonly panners: WeakMap<HTMLAudioElement, StereoPannerNode> = new WeakMap();
  private readonly pannerNodes: WeakMap<HTMLAudioElement, { readonly source: MediaElementAudioSourceNode; readonly panner: StereoPannerNode }> = new WeakMap();

  private qaObservation: { readonly readState: () => AudioStateSnapshot; readonly resources: string[] } | null = null;

  constructor(options: { readonly qaInstrumentation?: boolean } = {}) {
    this.setQaInstrumentation(options.qaInstrumentation === true);
    setBattleSfxContextProvider(() => this.sharedAudioContext());
    setBattleSfxVolume(this.volumes.se);
  }

  sharedAudioContext(): AudioContext | null {
    return this.ensureAudioContext();
  }

  // The player shell owns this capability, including title audio and shell teardown.
  // Revocation removes only our QA publications; it never stops or resets playback.
  setQaInstrumentation(enabled: boolean): void {
    if (typeof window === "undefined") return;
    const holder: Window & {
      __oprnAudioState?: () => AudioStateSnapshot;
      __oprnAudioObserved?: string[];
    } = window;
    if (enabled === true) {
      if (this.qaObservation) return;
      this.qaObservation = { readState: () => this.audioStateSnapshot(), resources: [] };
      holder.__oprnAudioState = this.qaObservation.readState;
      holder.__oprnAudioObserved = this.qaObservation.resources;
    } else if (this.qaObservation) {
      if (holder.__oprnAudioState === this.qaObservation.readState) delete holder.__oprnAudioState;
      if (holder.__oprnAudioObserved === this.qaObservation.resources) delete holder.__oprnAudioObserved;
      this.qaObservation = null;
    }
  }

  // 사용자 입력 언락 리스너 설치(1회). 브라우저 자동재생 정책 대응.
  installUnlockListeners(): void {
    this.unlockRequested = true;
    if (this.unlockInstalled) return;
    if (typeof window === "undefined") return;
    this.unlockInstalled = true;
    for (const type of UNLOCK_EVENTS) {
      window.addEventListener(type, this.onUnlockGesture, { capture: true, passive: true });
    }
  }

  private removeUnlockListeners(): void {
    if (!this.unlockInstalled || typeof window === "undefined") return;
    this.unlockInstalled = false;
    for (const type of UNLOCK_EVENTS) {
      window.removeEventListener(type, this.onUnlockGesture, { capture: true });
    }
  }

  private maybeRemoveUnlockListeners(): void {
    if (!this.unlockInstalled) return;
    if (!this.queue.unlocked || this.blockedTracks.size > 0) return;
    if (this.audioContext && this.audioContext.state === "suspended") return;
    this.removeUnlockListeners();
  }

  private readonly onUnlockGesture = (): void => {
    this.unlock();
  };

  // 잠금 해제 + 대기 큐 방출.
  unlock(): void {
    this.weather.unlock();
    this.atmosphere.unlock();
    unlockBattleSfx();
    if (this.audioContext?.state === "suspended") {
      void this.audioContext.resume()
        .then(() => this.maybeRemoveUnlockListeners())
        .catch((error: unknown) => console.warn("[audio] AudioContext resume failed", error));
    }
    for (const track of this.blockedTracks) {
      this.blockedTracks.delete(track);
      this.startPlayback(track);
    }
    if (!this.queue.unlocked) {
      const { state, flushed } = unlockQueue(this.queue);
      this.queue = state;
      for (const request of flushed) {
        this.playNow(request);
      }
    }
    this.maybeRemoveUnlockListeners();
  }

  isUnlocked(): boolean {
    return this.queue.unlocked;
  }

  setVolume(group: AudioVolumeGroup, volume: number): void {
    this.volumes[group] = clampVolume(volume);
    if (group === "se") {
      this.weather.setVolume(this.volumes.se);
      this.atmosphere.setVolume(this.volumes.se);
      setBattleSfxVolume(this.volumes.se);
    }
    // 재생 중인 트랙에 즉시 반영 — 정지 후 재생을 요구하지 않는다.
    for (const track of [...this.loopTracks.values(), ...this.oneShots, ...this.fadingTracks, ...(this.heldLoop ? [this.heldLoop] : [])]) {
      if (volumeGroupForChannel(track.channel) === group) this.updateTrackVolume(track);
    }
  }

  getVolume(group: AudioVolumeGroup): number {
    return this.volumes[group];
  }

  /** 효과음이 울리는 동안 BGM 을 level 배로 낮추고, holdMs 뒤 releaseMs 동안 되돌린다. 겹치면 더 낮은 값·더 늦은 끝을 쓴다. */
  duckBgm(level: number, holdMs: number, releaseMs = 350): void {
    if (typeof window === "undefined") return;
    const now = nowMs();
    const active = now < this.duckUntil + releaseMs;
    this.duckLow = active ? Math.min(this.duckLow, clampVolume(level)) : clampVolume(level);
    this.duckUntil = Math.max(active ? this.duckUntil : 0, now + Math.max(0, holdMs));
    this.applyBgmDuck(duckGainAt(this.duckLow, now - this.duckUntil, releaseMs));
    if (this.duckTimer !== null) return;
    this.duckTimer = window.setInterval(() => {
      const elapsed = nowMs() - this.duckUntil;
      this.applyBgmDuck(duckGainAt(this.duckLow, elapsed, releaseMs));
      if (elapsed >= releaseMs && this.duckTimer !== null) {
        window.clearInterval(this.duckTimer);
        this.duckTimer = null;
        this.duckLow = 1;
      }
    }, FADE_TICK_MS);
  }

  private applyBgmDuck(gain: number): void {
    if (gain === this.bgmDuck) return;
    this.bgmDuck = gain;
    for (const track of [...this.loopTracks.values(), ...this.fadingTracks]) {
      if (volumeGroupForChannel(track.channel) === "bgm") this.updateTrackVolume(track);
    }
  }

  // 재생 속도(템포). 재생 중인 모든 요소에 즉시 반영된다.
  setPlaybackRate(rate: number): void {
    this.playbackRate = clampNumber(rate, MIN_PLAYBACK_RATE, MAX_PLAYBACK_RATE, 1);
    for (const audio of this.liveElements()) {
      audio.playbackRate = this.playbackRate;
    }
  }

  getPlaybackRate(): number {
    return this.playbackRate;
  }

  // 스테레오 밸런스(-1 왼쪽 … 1 오른쪽). WebAudio 가 없으면 값만 보관한다.
  setPan(pan: number): void {
    this.pan = clampNumber(pan, -1, 1, 0);
    for (const audio of this.liveElements()) {
      this.applyPan(audio);
    }
  }

  getPan(): number {
    return this.pan;
  }

  // 다음 재생에 쓸 페이드인 길이(ms). 요청 옵션이 없을 때의 기본값이 된다.
  setFadeInMs(fadeInMs: number): void {
    this.fadeInMs = clampNumber(fadeInMs, 0, 60_000, DEFAULT_FADE_MS);
  }

  // 마지막으로 적용한(또는 다음 재생에 쓸) 페이드인 길이(ms).
  getFadeInMs(): number {
    return this.fadeInMs;
  }

  /** 현재 루프 채널(BGM/BGS/ambient)의 재생 위치(초). 재생 중이 아니면 0. */
  getChannelPosition(channel: AudioChannel): number {
    const track = this.loopTracks.get(channel);
    if (!track) return 0;
    const pos = track.audio.currentTime;
    return Number.isFinite(pos) && pos > 0 ? pos : 0;
  }

  // 브라우저 QA 훅이 읽는 현재 적용값.
  audioStateSnapshot(): AudioStateSnapshot {
    return {
      volume: { ...this.volumes },
      playbackRate: this.playbackRate,
      pan: this.pan,
      fadeInMs: this.fadeInMs,
      failures: listAudioFailures(),
    };
  }

  // playAudio 명령 처리. url 이 이미 해석된 상태로 전달된다.
  play(channel: AudioChannel, resourceId: string, url: string, loop: boolean, options?: AudioPlayOptions): void {
    if (typeof window === "undefined" || typeof Audio === "undefined") return;
    // QA-only request observation, not proof of audible output or successful decoding.
    this.qaObservation?.resources.push(resourceId);
    const gain = options?.gain;
    const fadeInMs = options?.fadeInMs;
    const playbackRate = options?.playbackRate;
    const pan = options?.pan;
    const positional = options?.positional === true;
    const request: AudioRequest = {
      channel,
      resourceId,
      url,
      loop,
      ...(gain === undefined ? {} : { gain: clampVolume(gain) }),
      ...(fadeInMs === undefined ? {} : { fadeInMs: Math.max(0, fadeInMs) }),
      ...(playbackRate === undefined ? {} : { playbackRate }),
      ...(pan === undefined ? {} : { pan }),
      ...(positional ? { positional } : {}),
    };
    if (options?.startAtSec !== undefined || options?.loopStartSec !== undefined || options?.loopEndSec !== undefined) {
      this.requestMeta.set(request, {
        ...(options.startAtSec === undefined ? {} : { startAtSec: options.startAtSec }),
        ...(options.loopStartSec === undefined ? {} : { loopStartSec: options.loopStartSec }),
        ...(options.loopEndSec === undefined ? {} : { loopEndSec: options.loopEndSec }),
      });
    }
    const { state, immediate } = requestAudio(this.queue, request);
    this.queue = state;
    if (immediate) this.playNow(immediate);
  }

  // 채널 정지(루프: 페이드아웃, 원샷: 즉시 성격상 대상 아님).
  stopChannel(channel: AudioChannel, fadeMs: number = DEFAULT_FADE_MS): void {
    // 아직 재생되지 않은 대기 요청도 제거.
    this.queue = this.dropPending(channel);
    const track = this.loopTracks.get(channel);
    if (!track) return;
    this.loopTracks.delete(channel);
    this.fadeOutAndDispose(track, fadeMs);
  }

  /**
   * 숨기 고리를 켜거나(resourceId·url) 끈다(null). 같은 소리면 그대로 둔다. 효과음 음량을 따른다.
   * 잠금 해제 전에는 켜지 않는다 — 숨기는 키 입력 뒤에만 일어난다.
   */
  holdLoop(resourceId: string | null, url: string | null, fadeMs = 400): void {
    if (typeof window === "undefined" || typeof Audio === "undefined") return;
    const current = this.heldLoop;
    if (resourceId && url && current?.resourceId === resourceId) return;
    if (current) {
      this.heldLoop = null;
      this.fadeOutAndDispose(current, fadeMs);
    }
    if (!resourceId || !url || !this.queue.unlocked) return;
    this.qaObservation?.resources.push(resourceId);
    const track: ManagedTrack = { channel: "se", resourceId, audio: this.createElement(url, true, this.playbackRate, 0), fadeTimer: null, gain: 1, fadeLevel: 0 };
    track.audio.volume = 0;
    this.heldLoop = track;
    void track.audio.play()?.catch?.(() => { if (this.heldLoop === track) this.heldLoop = null; this.disposeTrack(track); });
    this.fadeTo(track, 0, 1, fadeMs);
  }

  heldLoopResourceId(): string | null {
    return this.heldLoop?.resourceId ?? null;
  }

  // 세이브 로드/씬 종료: 모든 오디오 정지.
  stopAll(fade = false): void {
    if (this.heldLoop) {
      this.disposeTrack(this.heldLoop);
      this.heldLoop = null;
    }
    this.weather.stop();
    this.atmosphere.stop();
    this.queue = clearPending(this.queue);
    for (const track of this.loopTracks.values()) {
      if (fade) {
        this.fadeOutAndDispose(track, DEFAULT_FADE_MS);
      } else {
        this.disposeTrack(track);
      }
    }
    this.loopTracks.clear();
    for (const track of this.oneShots) {
      this.disposeTrack(track);
    }
    this.oneShots.clear();
    if (!fade) {
      for (const track of this.fadingTracks) this.disposeTrack(track);
    }
  }

  // 세이브 상태의 루프 채널(BGM/BGS) 재개. 원샷은 복원하지 않는다.
  resumeFromState(
    audio: AudioCommandState,
    resolve: (resourceId: string) => string | null,
    options?: AudioPlayOptions
  ): void {
    for (const channel of ["bgm", "bgs", "ambient"] as const) {
      const track = audio[channel];
      if (!track || !isLoopingChannel(channel)) continue;
      const url = resolve(track.resourceId);
      if (url === null) {
        this.warnMissing(track.resourceId, channel, "unresolved");
        continue;
      }
      this.play(channel, track.resourceId, url, track.loop, {
        ...options,
        ...(track.volume === undefined ? {} : { gain: authoredTrackGain(track.volume) }),
        ...(track.fadeInMs === undefined ? {} : { fadeInMs: track.fadeInMs }),
      });
    }
  }

  // ── 내부 ──

  private playNow(request: AudioRequest): void {
    if (isLoopingChannel(request.channel)) {
      this.playLoop(request);
    } else {
      this.playOneShot(request);
    }
  }

  // 이 요청에 적용할 페이드인 길이. 요청에 없으면 현재 기본값(setFadeInMs 로 바뀔 수 있다).
  // 적용값은 QA 훅에서 조회 가능하게 보관한다.
  private resolveFadeInMs(request: AudioRequest): number {
    const fadeInMs = request.fadeInMs === undefined ? this.fadeInMs : Math.max(0, request.fadeInMs);
    this.fadeInMs = fadeInMs;
    return fadeInMs;
  }

  private resolvePlaybackRate(request: AudioRequest): number {
    if (request.playbackRate !== undefined) {
      this.playbackRate = clampNumber(request.playbackRate, MIN_PLAYBACK_RATE, MAX_PLAYBACK_RATE, 1);
    }
    return this.playbackRate;
  }

  private resolvePan(request: AudioRequest): number {
    if (request.positional && request.pan !== undefined) return clampNumber(request.pan, -1, 1, 0);
    if (request.pan !== undefined) this.pan = clampNumber(request.pan, -1, 1, 0);
    return this.pan;
  }

  private playLoop(request: AudioRequest): void {
    const fadeInMs = this.resolveFadeInMs(request);
    const playbackRate = this.resolvePlaybackRate(request);
    const pan = this.resolvePan(request);
    const existing = this.loopTracks.get(request.channel);
    // 같은 트랙이 이미 루프 중이면 재시작하지 않는다(RM2K3 동작).
    if (existing && existing.resourceId === request.resourceId) {
      existing.audio.playbackRate = playbackRate;
      this.applyPan(existing.audio, pan);
      // An omitted gain is a request for the default, not "keep the previous one".
      // Otherwise a later plain replay of the same track silently inherits an old
      // authored volume and no longer matches the saved session record.
      existing.gain = request.gain ?? 1;
      this.updateTrackVolume(existing);
      return;
    }
    if (existing) {
      this.loopTracks.delete(request.channel);
      this.fadeOutAndDispose(existing, DEFAULT_FADE_MS);
    }
    const meta = this.requestMeta.get(request);
    const catalogLoop = request.channel === "bgm" ? ASTRA_OST_LOOP_POINTS[request.resourceId] : undefined;
    const loopStartSec = meta?.loopStartSec ?? catalogLoop?.startSec;
    const loopEndSec = meta?.loopEndSec ?? catalogLoop?.endSec;
    const loopPoints: GaplessLoopPoints | undefined =
      loopStartSec !== undefined
        ? { startSec: loopStartSec, ...(loopEndSec === undefined ? {} : { endSec: loopEndSec }) }
        : undefined;
    const startAtSec =
      meta?.startAtSec !== undefined && Number.isFinite(meta.startAtSec) && meta.startAtSec > 0
        ? meta.startAtSec
        : undefined;
    const useGapless = request.channel === "bgs" || request.channel === "bgm";
    const audio = useGapless
      ? this.createGaplessLoop(request.url, playbackRate, pan, loopPoints, startAtSec)
      : this.createElement(request.url, true, playbackRate, pan, startAtSec);
    audio.volume = 0;
    const track: ManagedTrack = {
      channel: request.channel,
      resourceId: request.resourceId,
      audio,
      fadeTimer: null,
      gain: request.gain ?? 1,
      fadeLevel: 0,
    };
    this.loopTracks.set(request.channel, track);
    this.startPlayback(track);
    this.fadeTo(track, 0, 1, fadeInMs);
  }

  private playOneShot(request: AudioRequest): void {
    // 원샷(SE/ME)의 요청별 옵션은 이 요청에만 적용하고 엔진의 전역 루프 기본값(fadeInMs/playbackRate/pan)을 덮지 않는다.
    const fadeInMs = request.fadeInMs === undefined ? 0 : Math.max(0, request.fadeInMs);
    const playbackRate = request.playbackRate === undefined
      ? this.playbackRate
      : clampNumber(request.playbackRate, MIN_PLAYBACK_RATE, MAX_PLAYBACK_RATE, 1);
    const pan = request.pan === undefined
      ? this.pan
      : clampNumber(request.pan, -1, 1, 0);
    const audio = this.createElement(request.url, false, playbackRate, pan);
    const track: ManagedTrack = {
      channel: request.channel,
      resourceId: request.resourceId,
      audio,
      gain: request.gain ?? 1,
      fadeTimer: null,
      fadeLevel: 0,
    };
    this.oneShots.add(track);

    // Native one-shots remain immediate unless this request explicitly authors a fade.
    this.fadeTo(track, 0, 1, fadeInMs);
    this.startPlayback(track);
  }

  private createElement(url: string, loop: boolean, playbackRate: number, pan: number, startAtSec?: number): HTMLAudioElement {
    // 웹 판본이 시작 전에 받아 쥔 소리(scenePreload.ts)면 그 바이트로 바로 재생한다.
    const audio = new Audio(preloadedAudioUrl(url) ?? url);
    audio.loop = loop;
    audio.preload = "auto";
    audio.playbackRate = playbackRate;
    if (startAtSec !== undefined && startAtSec > 0) {
      try {
        audio.currentTime = startAtSec;
      } catch {
        // 메타데이터 로드 전에는 예외를 던질 수 있으므로 loadedmetadata 에서 한 번 더 맞춘다.
      }
      if (typeof audio.addEventListener === "function") {
        const applyOffset = (): void => {
          audio.removeEventListener("loadedmetadata", applyOffset);
          try {
            if (audio.duration > 0 && Number.isFinite(audio.duration)) {
              audio.currentTime = startAtSec % audio.duration;
            } else {
              audio.currentTime = startAtSec;
            }
          } catch {
            /* ignore */
          }
        };
        audio.addEventListener("loadedmetadata", applyOffset);
      }
    }
    this.applyPan(audio, pan);
    this.attachToDocument(audio);
    return audio;
  }

  // BGM/BGS 루프: <audio loop> 는 감는 자리에서 끊긴다(gaplessLoop.ts 실측). WebAudio 가 없으면 예전 요소로.
  private createGaplessLoop(
    url: string,
    playbackRate: number,
    pan: number,
    loopPoints?: GaplessLoopPoints,
    startAtSec?: number,
  ): TrackAudio {
    const context = this.ensureAudioContext();
    if (!canUseGaplessLoop(context)) return this.createElement(url, true, playbackRate, pan, startAtSec);
    const audio = new GaplessLoopAudio(context, preloadedAudioUrl(url) ?? url, loopPoints);
    audio.playbackRate = playbackRate;
    audio.setPan(pan);
    if (startAtSec !== undefined && startAtSec > 0) {
      audio.currentTime = startAtSec;
    }
    return audio;
  }

  // 생성한 오디오 요소를 문서에 달아도 재생 동작은 변하지 않는다(controls 없는 audio 는
  // 렌더링되지 않는다). 대싼 볼륨·재생속도가 실제 반영됐는지를 브라우저 QA 가
  // `document.querySelector("audio")` 로 교차 검증할 수 있게 된다.
  private attachToDocument(audio: HTMLAudioElement): void {
    if (typeof document === "undefined" || !document.body) return;
    try {
      audio.setAttribute("data-oprn-audio", "1");
      document.body.append(audio);
    } catch {
      // 향상 DOM 구현이 아닌 환경(단위 테스트 mock) — 재생 경로에는 아무 어향도 없다.
    }
  }

  // 재생 중인 모든 요소(루프 트랙 + 원샷).
  private *liveElements(): Generator<TrackAudio> {
    for (const track of this.loopTracks.values()) yield track.audio;
    for (const track of this.oneShots) yield track.audio;
    for (const track of this.fadingTracks) yield track.audio;
  }

  // 팬 적용. 그래프가 아직 없고 중앙(0)이면 아무것도 만들지 않는다(지연 생성).
  private applyPan(audio: TrackAudio, pan: number = this.pan): void {
    if (audio instanceof GaplessLoopAudio) {
      audio.setPan(pan);
      return;
    }
    const existing = this.panners.get(audio);
    if (existing) {
      existing.pan.value = pan;
      return;
    }
    if (pan === 0) return;
    const panner = this.createPanner(audio);
    if (panner) panner.pan.value = pan;
  }

  private createPanner(audio: HTMLAudioElement): StereoPannerNode | null {
    const context = this.ensureAudioContext();
    if (context === null) return null;
    try {
      const source = context.createMediaElementSource(audio);
      const panner = context.createStereoPanner();
      source.connect(panner);
      panner.connect(context.destination);
      this.panners.set(audio, panner);
      this.pannerNodes.set(audio, { source, panner });
      return panner;
    } catch {
      // 단일 요소 라우팅 거부(CORS·mock 등)는 이 요소의 팬만 건너뛰고 전역 WebAudio(BGS 등)는 살려 둔다.
      return null;
    }
  }

  private ensureAudioContext(): AudioContext | null {
    if (this.webAudioUnavailable) return null;
    if (this.audioContext) return this.audioContext;
    const Ctor = (globalThis as { AudioContext?: typeof AudioContext; webkitAudioContext?: typeof AudioContext })
      .AudioContext ??
      (globalThis as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    if (typeof Ctor !== "function") {
      this.webAudioUnavailable = true;
      return null;
    }
    try {
      const context = new Ctor();
      this.audioContext = context;
      if (context.state === "suspended") {
        if (this.unlockRequested) this.installUnlockListeners();
        if (typeof context.resume === "function") {
          void context.resume()
            .then(() => this.maybeRemoveUnlockListeners())
            .catch(() => {});
        }
      }
      return context;
    } catch {
      this.webAudioUnavailable = true;
      return null;
    }
  }

  private startPlayback(track: ManagedTrack): void {
    const { audio, resourceId } = track;
    const active = (): boolean => this.loopTracks.get(track.channel) === track || this.oneShots.has(track);
    const release = (): void => {
      if (this.loopTracks.get(track.channel) === track) this.loopTracks.delete(track.channel);
      this.oneShots.delete(track);
      this.disposeTrack(track);
    };
    const failed = (reason: string): void => {
      if (!active()) return;
      this.warnMissing(resourceId, track.channel, reason);
      release();
    };
    const onError = (): void => failed(mediaErrorReason("error" in audio ? audio.error?.code : undefined));
    if (!this.mediaCleanup.has(audio)) {
      audio.addEventListener("error", onError);
      audio.addEventListener("ended", release);
      this.mediaCleanup.set(audio, () => {
        audio.removeEventListener("error", onError);
        audio.removeEventListener("ended", release);
      });
    }
    const result = audio.play();
    if (result && typeof result.catch === "function") {
      void result.catch((error: unknown) => {
        if (!active()) return; // A deliberate stop/replacement can reject pending play().
        if (error instanceof DOMException && error.name === "NotAllowedError") {
          this.blockedTracks.add(track);
          if (this.unlockRequested) this.installUnlockListeners();
          return;
        }
        failed(error instanceof DOMException && error.name === "NotSupportedError" ? "source" : `play:${error instanceof Error ? error.name : "unknown"}`);
      });
    }
  }

  private updateTrackVolume(track: ManagedTrack): void {
    const group = volumeGroupForChannel(track.channel);
    track.audio.volume = this.volumes[group] * track.gain * track.fadeLevel * (group === "bgm" ? this.bgmDuck : 1);
  }

  private fadeOutAndDispose(track: ManagedTrack, fadeMs: number): void {
    this.blockedTracks.delete(track);
    if (fadeMs <= 0) {
      this.disposeTrack(track);
      return;
    }
    this.fadingTracks.add(track);
    this.fadeTo(track, track.fadeLevel, 0, fadeMs, () => this.disposeTrack(track));
  }

  private fadeTo(
    track: ManagedTrack,
    from: number,
    to: number,
    durationMs: number,
    onComplete?: () => void
  ): void {
    this.clearFade(track);
    const target = clampVolume(to);
    if (typeof window === "undefined" || durationMs <= 0) {
      track.fadeLevel = target;
      this.updateTrackVolume(track);
      onComplete?.();
      return;
    }
    const startedAt = nowMs();
    track.fadeLevel = clampVolume(from);
    this.updateTrackVolume(track);
    track.fadeTimer = window.setInterval(() => {
      const elapsed = nowMs() - startedAt;
      track.fadeLevel = computeFadeVolume(from, target, elapsed, durationMs);
      this.updateTrackVolume(track);
      if (isFadeComplete(elapsed, durationMs)) {
        this.clearFade(track);
        onComplete?.();
      }
    }, FADE_TICK_MS);
  }

  private clearFade(track: ManagedTrack): void {
    if (track.fadeTimer !== null && typeof window !== "undefined") {
      window.clearInterval(track.fadeTimer);
    }
    track.fadeTimer = null;
  }

  private disposeTrack(track: ManagedTrack): void {
    this.blockedTracks.delete(track);
    this.mediaCleanup.get(track.audio)?.();
    this.mediaCleanup.delete(track.audio);
    this.fadingTracks.delete(track);
    this.clearFade(track);
    if (!(track.audio instanceof GaplessLoopAudio)) {
      const nodes = this.pannerNodes.get(track.audio);
      if (nodes) {
        try { nodes.source.disconnect?.(); } catch { /* ignore */ }
        try { nodes.panner.disconnect?.(); } catch { /* ignore */ }
        this.pannerNodes.delete(track.audio);
        this.panners.delete(track.audio);
      }
    }
    this.hardStop(track.audio);
  }

  private hardStop(audio: TrackAudio): void {
    try {
      audio.pause();
      audio.currentTime = 0;
      audio.src = "";
      if (typeof audio.remove === "function") audio.remove();
    } catch {
      // 일부 환경에서 src 리셋이 예외를 던질 수 있으나 정지 목적은 달성됨.
    }
  }

  private dropPending(channel: AudioChannel): AudioQueueState {
    if (isLoopingChannel(channel)) {
      const { [channel]: _dropped, ...rest } = this.queue.loopPending;
      return { ...this.queue, loopPending: rest };
    }
    return { ...this.queue, oneShotPending: this.queue.oneShotPending.filter((r) => r.channel !== channel) };
  }

  private warnMissing(resourceId: string, channel: AudioChannel, reason: string): void {
    recordAudioFailure({ resourceId, reason, channel });
    if (this.warnedMissing.has(resourceId)) return;
    this.warnedMissing.add(resourceId);
    console.warn(`[audio] 오디오 로드/디코딩 실패: ${resourceId}. 파일 형식과 경로를 확인하세요. 카탈로그 BGM은 npm run bgm:install 후 서버를 다시 시작하세요.`);
  }
}
