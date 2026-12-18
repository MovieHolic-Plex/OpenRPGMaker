// scripts/lib/releaseAssets.d.mts
// scripts/lib/releaseAssets.mjs 의 타입 선언.

/** 릴리스에 있어야 하는 데스크톱 자산 이름 6개(버전 없는 고정 이름 3 + 버전 이름 3). */
export function requiredDesktopAssets(version: string): readonly string[];

export type ReleaseAssetLike = {
  readonly name?: string;
  readonly size?: number;
  readonly state?: string;
};

export type DesktopAssetsCheck = {
  readonly ok: boolean;
  readonly missing: readonly string[];
  readonly empty: readonly string[];
};

/** 없는 이름과 크기 0 인 자산을 가려낸다. */
export function checkDesktopAssets(version: string, assets: ReadonlyArray<ReleaseAssetLike>): DesktopAssetsCheck;

/** vX.Y.Z 태그 중 가장 높은 것(없으면 null). */
export function highestReleaseTag(tags: Iterable<string>): string | null;

export type GraphqlReleaseNodeLike = {
  readonly databaseId?: number | null;
  readonly tagName?: string | null;
  readonly isDraft?: boolean;
  readonly createdAt?: string | null;
  readonly publishedAt?: string | null;
};

/** REST /releases 목록에 누락된 GraphQL 릴리스(주로 지연된 초안)를 중복 없이 합친다. */
export function mergeGraphqlDraftReleases<T extends Record<string, unknown>>(
  restReleases: ReadonlyArray<T> | null | undefined,
  graphqlNodes: ReadonlyArray<GraphqlReleaseNodeLike> | null | undefined,
): Array<Record<string, unknown>>;

export type PublishedReleaseLike = {
  readonly tag_name?: string | null;
  readonly draft?: boolean;
  readonly published_at?: string | null;
};

export type PublishedBaseline = {
  readonly sinceTag: string;
  readonly lastPublishedAt: string;
  readonly tagPublishedAt: string;
};

/** 발행된 vX.Y.Z 릴리스 목록에서 가장 높은 semver 기준 태그(sinceTag)와 가장 최근 발행 시각(lastPublishedAt)을 뽑는다. */
export function selectPublishedBaseline(releases: ReadonlyArray<PublishedReleaseLike> | null | undefined): PublishedBaseline | null;
