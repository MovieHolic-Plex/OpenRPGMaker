// 『폴른 스타』 숲의 떨어진 별 — 오프닝 crash 컷(그을린 구덩이에 누운 관 모양 은빛 배)에 맞춘, 동서로 누운 별의 관 48×32(3×2칸).
// 3/4 탑뷰: 머리 쪽 어깨가 가장 넓고 둥근 두 끝으로 좁아지는 관 모양 볼록 은빛 뚜껑(긴 반사광·테 두른 타원 유리창·빛나는 별 문양·발 쪽 지그재그 금) + 끊기지 않은 테와 이음매 + 남쪽 앞면 8행(매끈한 그러데이션·고른 리벳 줄·발 쪽 그을음). 코드 손 도트(스크립트 행 그리기), 생성 그림 없음.
// 이전에는 버들항 하수도 돌 관(평평한 석판)이었다 — 추락한 배가 아니라 무덤으로 읽혔다(VQA r6 major).
import { bakeWorkshopObject, workshopAssetId } from "@/project/workshopTiles";
import type { GameMap, Project } from "@/project/types";

export const FS_VESSEL_PNG = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADAAAAAgCAYAAABU1PscAAAHtklEQVR42u2Yf2wT5xnHP3Ecx0Eh2FZkzq6VXEuWmMgsUdJBYIhFkE2s3SZWBoqiqto/bBLa0GikCaGpYtX+YNXa/ZKYhlA1TRPrOnWqWqaiLrCMDUgiGpnEWCZNOvt0tS+nq+24l+AE19kfx13smABT22mbeP56/dx7l+/3+3zf533fwMN4GA/jfzqq/p3JDa7O5UDAj9vrw7vRZ+XV2RQZNYUsJ8llw1X/VQRM0G1buti/fzdik4BP8ACQUtIAxCWFpKLiF7x0cpxoROP3N/v/I8TsDwJ88OgA7cEADU4bALl80Zr34i9fZfC7B4F2UkoawREEYgw+MWCRq6stMJNIL8cTKilZ5ebk+CdGyr4W+C1d3fz45CA+wYPbtc4Cb0Ymu2BVAMDtWgdA/bpeBKDO4ymbf2vRTjyhsn//buoGdjGTSHP1cmT541bJfi/w7cGABTazyjIAdbUFUrJq5VNKmg2OYZTpGNmmND7Bg0/wlBEVmwTiksKmZg8QAkLEEyqHt50lGmlZ/vmlLzA5/s4Dk7HfC7yp8pWxCeIJteJlsdkLwOysbBFzESMa0aiula15po1SsnpnbmXhhRbDeuvH5jnY34csBZeVZIpseo64tDYZ+73Ah69PMJNI0zR8jCf6BYSWIMq0AbAYKSA1nwRgJmEonFTSdAqU5cy8GTOJNJuaPdZzc12Y31WStWxwNbKzdwfx9yRkScbl2bC8FpEyKbwbffgEj6V82+JztAmw45ILZ9RDUcwCAra4h7yW5EzoBzTdLnAp8ewdS5RHKQmzgqWVXF3VYqQAwIXzb/LWkJumrd9EujaEo5Dh8Z7tdyViL1V/8OgAbtc6MtkFZmdlgi1BHvtSmLT8D6v7dD13HFqhOOXgO68ukdeSnOYlZppPEk+oRDWN1iUnw6vApWQVdTZVkTP3kWhEs/J79n6VLZ2tAEw27GR9gxNZkhH8xt4j0rlskrCvVt9cjDOJNG2LMZyNfgBGkllemR4iEAwgx2TqWwPYigXyWrJC+diUzp9G3mZhScbZ6Oczgo93lRXwl6+PA1h5W84Gu1beNyuwdeAESq6INPQbqwr37UKZ7ELFJBN8jyjS39LHKy1DhKcV8ktFdEkCspV2aCjyzJEz+MUC8oUxntxzCL9TYOzPb/DknkMk43be/9vr+L72RS6d/i0A4Xh5BSbDQ4gBJz2BPmRJLvt+o6d5WUsnqsqae2m7A6yyHjv/uxXfFqYrCJp/OCWrtC45rXz/XoHv7w4hNntpasnz9I5GxGYvu4IBevp0fAEvXUERoOy9C+ff5IWfvMwH3j7izp1cjOtcG7lqdCu/D5dnQ2UFSv3pEzz4BS/FYcMiydfjsK8E8LRCfqJI+j3JsFBTuX0mgLyW5MTPruES83w0GqG6ACPOGO9fjjBWgGzcya2J64zN6+S1JLEpHZsITMO+gwcQH2tiMjzE+gYnoliPbDPsY7ZWM6oBap3CiY0+Pwdaz9BYF2axrg97dTWRmi08vXyOP4xofDRXzweKDa1m3gKvjY9w5rDOzUe+h9jsZdvWEJ8NjVJNnvmGpzj+rV6+/rnNfHhrgSP7ehHXF4jLsxzaux1xw20kSWNvdxs1dhf9B1WqyfNuro3cXI63z/2FySmJD9fvQnPZkdOL/HP0r7Ru3kyhcJvcXJaFW3M/tAPksuGqyXGWv32qm18fvoHQcoxbUowdW1/mCic5HD9GV88Q7aFGYy9ojBH1aoxrBYbnn2XgQN/KhrZo2GHw6ABxSWF2VmZTs4fX3hjm6uUI2z8fsjZGX8BrrZ3CuE5xymijsUiMdB6eed5YQ36nwLnwCJck6f6L+NToAL2RX9AeaiToeAGXECP6FTvFSIFIRKHQqjPlyAPQKUKw5jR26axxDhrXiUzphOPw95EX6ejuQGxeAXlzchxfwFvWQk37xm4b1lOSKXQ9Q+PWL5eBz8adFJUbKA4RWYqjpRPlbdSsAoD41I8YHlW5fuo6GdXDiW9ohPqFFZaRPMVIgedj7fQ+upeBpj5D1dsqu3gJmwgdj3awY1uIK6ORCsA7toV4Tb5Y0QgmCiu/dUni4nmF7NJF8tI6lCs/5fGe7SjJ1P1Po37Be2fUwfBbKYbnj7BEiKSiWmqmalTA6Odn/zhUARLgymikIpeSVQu82TgyagpWmhD19W505QZjZ0/gbPST15J46t3Wc1P9CgJmFX51Cjq6OyrArN5BzbEv4LVyppK1NeXAS7vc6h0ZYEJzEi06cXmw2mQwFDQ6j2OebHqOayNXy8DftQKlVjKvjSbI1dv/3Y4EbUA07eKR2RTejb4KsKW/M6oxXsglieJE1zNlPT4WiaHrGZaKbhy2TAX4NS1kktjS1X1X1VerWQp0QnOuCXYhZxw73F6fBd7y/B2gsmTsiiZoE89ax2nbWg8MEu+sWf5SQKW5aNFQ0gSYUVPWWNczFcov5JKkc8a3HTaDBICnwfD63VR/oDuxSULGsFPZeUktV7ZUUVPJ1UBNVc1xOoelsMNmPPM0mBegRJWWTny8S/39SKwol6wA6bBlWLijailQcFtV8DS4AbdFOpcNV+Wyn/L/hcSmzuVyQOVeXWtcX9ICdT1Dfb37ntfET43AajKlvi4FvBr0JwX2/zL+BVwJpBGgQNpHAAAAAElFTkSuQmCC";
const VESSEL_KIT = "workshop:fallen-star-vessel";

/** 숲 맵 칩셋에 별의 관 3×2 칸을 굽고, 왼쪽 위 (x, y) 에 놓는다. 두 줄 모두 막힌다. */
export function placeFallenStarVessel(project: Project, map: GameMap, x: number, y: number): void {
  const tileset = project.tilesets[map.tilesetId]!;
  const before = (tileset.tileGrafts ?? []).length;
  const kit = bakeWorkshopObject(project as unknown as Parameters<typeof bakeWorkshopObject>[0], map.tilesetId, {
    objectId: VESSEL_KIT, title: "떨어진 별의 관", description: "그을린 구덩이에 누운 관 모양 은빛 배 — 유리창·빛나는 이음매(폴른 스타 숲)",
    kind: "floor", columns: 3, rows: 2, footRows: 2, risePx: 0, use: ["추락지"], gridHash: "fallen-star-vessel-ogv2",
    asset: { id: workshopAssetId(FS_VESSEL_PNG), dataUrl: FS_VESSEL_PNG, width: 48, height: 32 },
    cells: [0, 1, 2, 3, 4, 5].map((k) => ({ sourceTile: k, dx: k % 3, dy: Math.floor(k / 3) })),
    provenance: { aiGenerated: false, tool: "object-gen-v2 Carbon Medium (tiledata/ogv2-fallen-p2/pieces/fs-p2-ws-fallen-star-vessel.png); 3/4 관문 미통과 — 오너 면제 owner-ogv2-fallen-p2-2026-11-29" },
  });
  for (const g of (tileset.tileGrafts ?? []).slice(before)) { g.sourceTileSize = 16; g.sourceTilesPerRow = 3; }
  kit.rows.forEach((row, dy) => row.upperTiles?.forEach((id, dx) => {
    const cx = x + dx, cy = y + dy;
    if (id < 0 || cx < 0 || cy < 0 || cx >= map.width || cy >= map.height) return;
    map.upperTiles[cy * map.width + cx] = id;
  }));
}
