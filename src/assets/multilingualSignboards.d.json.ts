declare const data: {
  readonly version: number;
  readonly locales: readonly string[];
  readonly entries: readonly {
    readonly kitId: string;
    readonly tilesetId: string;
    readonly partId: string;
    readonly dx: number;
    readonly dy: number;
    readonly w: number;
    readonly h: number;
    readonly style: string;
    readonly emblem: string;
    readonly labels: { readonly ko: string; readonly en: string; readonly ja: string; readonly zh: string };
    readonly overlayKits?: Readonly<Record<string, string>>;
  }[];
};
export default data;
