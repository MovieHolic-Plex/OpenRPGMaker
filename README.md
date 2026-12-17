<div align="center">

<img src="showcase/images/icon.png" width="96" alt="OPRN" />

# OPRN Studio

### Make your own pixel-art JRPG — just describe it.

**English** · [中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

[![Windows Download (EXE)](https://img.shields.io/badge/Windows-Download%20EXE-2563eb?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/MovieHolic-Plex/OpenRPGMaker/releases/latest/download/OPRN.Studio-windows-setup.exe)
[![Linux Download (AppImage)](https://img.shields.io/badge/Linux-Download%20AppImage-eab308?style=for-the-badge&logo=linux&logoColor=black)](https://github.com/MovieHolic-Plex/OpenRPGMaker/releases/latest/download/OPRN.Studio-linux.AppImage)

[![Play the demos](https://img.shields.io/badge/play%20the%20demos-play.openrpgmaker.com-10b981)](https://play.openrpgmaker.com/)
[![Asset Store](https://img.shields.io/badge/asset%20store-store.openrpgmaker.com-f59e0b)](https://store.openrpgmaker.com/)
[![Website](https://img.shields.io/badge/website-openrpgmaker.com-5865f2)](https://openrpgmaker.com/)
[![Latest release](https://img.shields.io/github/v/release/MovieHolic-Plex/OpenRPGMaker?label=release&color=64748b)](https://github.com/MovieHolic-Plex/OpenRPGMaker/releases)
[![Editor: SUL](https://img.shields.io/badge/editor-Sustainable%20Use-0ea5e9)](LICENSE.md)
[![Runtime: MIT](https://img.shields.io/badge/runtime-MIT-22c55e)](LICENSE-RUNTIME.md)

<a href="https://play.openrpgmaker.com/games/fallen-star"><img src="https://cdn.openrpgmaker.com/readme/v2/fallen-star-opening.gif" width="92%" alt="The opening of Fallen Star, a demo JRPG made with OPRN Studio — a star falls over a walled capital at night" /></a>

<sub><b>Fallen Star</b> — a demo JRPG made in OPRN Studio. <a href="https://play.openrpgmaker.com/games/fallen-star">Play it in your browser →</a></sub>

<br/>

[Demos](#play-the-demos) · [What's new](#whats-new) · [Highlights](#highlights) · [Screens](#a-look-inside) · [Worlds](#ready-made-worlds) · [Download](#download) · [Quick start](#quick-start) · [License](#license)

</div>

---

**OPRN Studio is a tile-based JRPG maker with an AI assistant built in.**
Draw maps, place events and test-play instantly — or tell the assistant
*"build a harbor village with a church and a tavern"* and watch it lay the tiles, doors and NPCs for you.
Maps are built from 16px pixel-art tiles, the editor speaks four languages, and the games you make are yours.

## Play the demos

Every demo below was made with OPRN Studio and runs in the browser — no install.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://play.openrpgmaker.com/games/fallen-star"><img src="https://cdn.openrpgmaker.com/readme/v2/cover-fallen-star.jpg" alt="Fallen Star title screen: an observatory under a falling star" /></a><br/>
      <b><a href="https://play.openrpgmaker.com/games/fallen-star">Fallen Star</a></b> · RPG<br/>
      <sub>A machine girl wakes inside a star that fell in the eastern woods. Find the signal to send her home before the inquisitor does. Act 1 and the start of Act 2, with battles, cutscenes and saves. Keyboard or touch.</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://play.openrpgmaker.com/games/first-love"><img src="https://cdn.openrpgmaker.com/readme/v2/cover-first-love.jpg" alt="First Love: a conversation at an office" /></a><br/>
      <b><a href="https://play.openrpgmaker.com/games/first-love">First Love</a></b> · Romance<br/>
      <sub>On your first day at work, your mentor turns out to be the senior you knew ten years ago — but he says "Nice to meet you." Three endings, about 20 minutes. Plays on phones.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://play.openrpgmaker.com/games/shitamachi-fourth-season"><img src="https://cdn.openrpgmaker.com/readme/v2/cover-shitamachi.jpg" alt="A Tokyo shopping street with a crosswalk" /></a><br/>
      <b><a href="https://play.openrpgmaker.com/games/shitamachi-fourth-season">The Fourth Season of Shitamachi</a></b> · Romance<br/>
      <sub>Back in an old Tokyo shopping street on the eve of the lantern festival. Who will you walk the lantern road with? Four endings, about 15 minutes.</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://play.openrpgmaker.com/games/maou-konbini"><img src="https://cdn.openrpgmaker.com/readme/v2/cover-maou-konbini.jpg" alt="Title screen: the demon lord in front of a convenience store" /></a><br/>
      <b><a href="https://play.openrpgmaker.com/games/maou-konbini">The Demon Lord Reborn, Now Working at a Convenience Store</a></b> · Comedy<br/>
      <sub>The demon lord wakes up in a studio flat in modern Japan with zero yen. Three days of shifts, a hero to face again, three endings.</sub>
    </td>
  </tr>
</table>

<div align="center"><a href="https://play.openrpgmaker.com/"><b>See every game on OPRN PLAY →</b></a></div>

## What's new

Since the first public release in early October 2026:

- 🔌 **Sandboxed plugin system.** Extend your game and editor with single-file TypeScript plugins running inside an isolated QuickJS-wasm sandbox — no raw JS monkey-patching. Add game-theme-native HUD overlays and menu tabs, custom event commands, battle/shop/field hooks, New Game+ meta saves, and editor tabs or linters. Includes 10 built-in starter plugins (stamina dash, battle combo, roguelike relics, achievements, speedrun timer, bounty board and more) and sharing as asset-store packs.
- 🎮 **Play on phones and tablets.** Exported games have touch controls — an on-screen stick, tap-to-walk and tap-to-talk, touch-sized menus — and the layout fits portrait and landscape screens. Games on OPRN PLAY keep cloud saves.
- 🎵 **The assistant picks assets for you.** It searches the asset store by scene and feel, installs music and wires it into your maps. It can also read player reviews of your game, draft replies and write update news.
- 🏰 **Themed dungeons.** Forest, ice, swamp, pyramid, lava, mines, catacombs, wizard towers and more, with stairs, levers, gates and a boss room.
- 🧩 **Bigger jobs for the assistant.** Party splits with switch puzzles, stealth patrols, party bonds with campfire talks, snow and forest routes, and mid-battle guests.
- ⚔️ **Deeper battles.** Combo techs for up to four party members, interrupting enemy charge-ups, weaknesses you discover by hitting them, physical and magic damage rates, and a staging editor for cut-ins.
- 🛠️ **Workshop.** Make a map object, a walking character or a terrain from one line of text — or from a photo — and pick the version you like.
- 🛒 **A growing asset store.** 40 free assets today, including 18 music packs, five tilesets and 15 face and portrait packs.

## Highlights

| | |
|---|---|
| 🤖 **AI assistant** | Builds maps, villages, interiors, dungeons, events and dialogue from plain language. Sign in with Google (Gemini) or ChatGPT (Codex) — no API key needed. |
| 🛒 **Asset store** | Free tilesets, walking sprites, portraits and music at [store.openrpgmaker.com](https://store.openrpgmaker.com/). Search it from the editor and install in one click in the desktop app. Share your own, too. |
| 🔌 **Plugins** | Single-file TypeScript plugins isolated in a QuickJS-wasm sandbox with explicit permissions, declarative HUD & menu UI, 10 built-in starters, editor extensions, and asset-store pack support. |
| 🎨 **Pixel worlds** | A Roman-style harbor city, a Joseon-era Korean village, a Japanese city, a magic school, cozy interiors and themed dungeons. |
| 🗺️ **Full editor** | Layered tile maps, height and cliffs, world maps, a database for actors, skills, items and enemies, and a classic event-command list with switches, variables and branches. |
| 🎬 **Presentation** | Animated title screens, opening cinematics, camera moves, letterboxing, parallax backgrounds and dialogue portraits with 16 expressions. |
| ⚔️ **Side-view battles** | Pixel battlers, skills, states, combo techs and rewards — all driven by your database. |
| 🌐 **Play anywhere** | Test-play inside the editor, export a web game, publish it on [OPRN PLAY](https://play.openrpgmaker.com/). The exported player is MIT-licensed. |
| 🌏 **Four languages** | The editor speaks English, 中文, 日本語 and 한국어. |

## A look inside

<img src="https://cdn.openrpgmaker.com/readme/v2/editor-capital2.jpg" alt="The OPRN Studio editor showing a walled capital city with canals, towers and a market square" />
<p align="center"><sub>The capital of Fallen Star, open in the editor</sub></p>

<table>
  <tr>
    <td width="50%"><img src="https://cdn.openrpgmaker.com/readme/v2/editor-assistant.jpg" alt="The assistant panel next to the map, working on a request to build a flower garden" /><br/><sub>Ask in plain words — the assistant works on the map you are looking at</sub></td>
    <td width="50%"><img src="https://cdn.openrpgmaker.com/readme/v2/editor-database.jpg" alt="The database window listing actors with face portraits and starting stats" /><br/><sub>Database — actors, classes, skills, items and enemies</sub></td>
  </tr>
  <tr>
    <td width="50%"><a href="https://store.openrpgmaker.com/"><img src="https://cdn.openrpgmaker.com/readme/v2/store-assets.jpg" alt="The OPRN asset store front page" /></a><br/><sub>Asset store — every asset is free</sub></td>
    <td width="50%"><a href="https://play.openrpgmaker.com/games/fallen-star"><img src="https://cdn.openrpgmaker.com/readme/v2/play-fallen.jpg" alt="The Fallen Star page on OPRN PLAY" /></a><br/><sub>OPRN PLAY — games made with OPRN Studio</sub></td>
  </tr>
</table>

### Scenes from the demos

<table>
  <tr>
    <td width="33%"><img src="https://cdn.openrpgmaker.com/readme/v2/fallen-gate.jpg" alt="An inquisitor's procession arrives at the capital gate" /></td>
    <td width="33%"><img src="https://cdn.openrpgmaker.com/readme/v2/maou-throne.jpg" alt="A side-view battle in a throne room" /></td>
    <td width="33%"><img src="https://cdn.openrpgmaker.com/readme/v2/shitamachi-bakery.jpg" alt="Talking with a friend in a bakery" /></td>
  </tr>
  <tr>
    <td width="33%"><img src="https://cdn.openrpgmaker.com/readme/v2/fallen-field.jpg" alt="A town square with a conversation window" /></td>
    <td width="33%"><img src="https://cdn.openrpgmaker.com/readme/v2/maou-room.jpg" alt="A small studio flat in modern Japan" /></td>
    <td width="33%"><img src="https://cdn.openrpgmaker.com/readme/v2/first-love-flashback.jpg" alt="A flashback in an office, with two portraits" /></td>
  </tr>
</table>

## Ready-made worlds

Bundled tilesets ship with reference documents the assistant can read, so it can build with them from day one.

<table>
  <tr>
    <td width="50%"><img src="https://cdn.openrpgmaker.com/readme/v2/willow-bend2.jpg" alt="A riverside village with timber-framed houses and a church" /><br/><sub>Riverside village</sub></td>
    <td width="50%"><img src="https://cdn.openrpgmaker.com/readme/v2/map-joseon-palace.jpg" alt="A Joseon-era royal palace map" /><br/><sub>Joseon-era palace</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="https://cdn.openrpgmaker.com/readme/v2/map-japanese-town.jpg" alt="A modern Japanese town map" /><br/><sub>Japanese town</sub></td>
    <td width="50%"><img src="https://cdn.openrpgmaker.com/readme/v2/map-joseon-village.jpg" alt="A Joseon-era village by a stream" /><br/><sub>Joseon-era village by a stream</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="https://cdn.openrpgmaker.com/readme/v2/play-japanese-house.png" alt="A Japanese house interior in play mode" /><br/><sub>A Japanese house, in play mode</sub></td>
    <td width="50%"><img src="https://cdn.openrpgmaker.com/readme/v2/map-tram-street.png" alt="A street with a tram line" /><br/><sub>A street with a tram line</sub></td>
  </tr>
</table>

## Download

Desktop builds for Windows, Linux and macOS are attached to each [release](https://github.com/MovieHolic-Plex/OpenRPGMaker/releases). The buttons at the top download the newest one.

- **Windows** — run the installer (`OPRN.Studio-windows-setup.exe`). It installs for your user only (no admin) and opens the app; later launches start right away. A no-install [portable EXE](https://github.com/MovieHolic-Plex/OpenRPGMaker/releases/latest/download/OPRN.Studio-windows.exe) is also attached, but it unpacks itself on every launch and is much slower to open.
- **Linux** — `chmod +x` the AppImage, then run it.
- **macOS** — download the [Apple Silicon DMG](https://github.com/MovieHolic-Plex/OpenRPGMaker/releases/latest/download/OPRN.Studio-mac-arm64.dmg) or the [Intel DMG](https://github.com/MovieHolic-Plex/OpenRPGMaker/releases/latest/download/OPRN.Studio-mac-x64.dmg) and drag the app into Applications. The app is not signed or notarized by Apple, so the first launch shows a warning: close it, then open **System Settings > Privacy & Security** and click **Open Anyway** (on macOS 15 and later, right-click > Open no longer skips the warning).

If a button shows "Not Found", a new release is still uploading. Pick the previous one from the [release list](https://github.com/MovieHolic-Plex/OpenRPGMaker/releases).

## Quick start

To run from source. You need [Node.js 24 LTS](https://nodejs.org/).

```bash
npm ci
npm run mac:launch   # macOS / Linux — asks for a project folder, then opens http://127.0.0.1:9999
```

On first launch, enter the full path of a **new** folder; your project is saved there as SQLite plus asset files.
Click the AI chip at the top right to sign in.

The full 281-track music pack is the public [bgm-v1 release](https://github.com/MovieHolic-Plex/OpenRPGMaker/releases/tag/bgm-v1) (`rpg-zzu-bgm-v1.tar`), separate from the desktop downloads above. From a source checkout, `npm run bgm:install` downloads that asset over HTTPS and checks the committed SHA-256. The GitHub CLI is only a fallback.

## For developers

```bash
npm ci
npm run dev              # dev server (http://localhost:9999)
npm run build:packaged   # hosted / desktop renderer build
npm run build:player     # standalone web-game player
npm start -- --project-dir /path/to/project   # serve an existing SQLite project
npm test                 # unit tests (GitHub CI; locally exits unless OPRN_LOCAL_TESTS=1)
```

- Architecture, data and editor guides live in [`openwiki/`](openwiki/) — start with [`openwiki/quickstart.md`](openwiki/quickstart.md) and [`openwiki/PROJECT_WIKI.md`](openwiki/PROJECT_WIKI.md).
- Plugin authoring & architecture guide (QuickJS-wasm sandbox, `definePlugin(...)` TypeScript API, Phase 1–4 hooks, declarative UI DSL, and 10 starter templates): [`openwiki/plugins.md`](openwiki/plugins.md).
- Coding agents: read [`AGENTS.md`](AGENTS.md) first.
- Stack: Phaser + vanilla TypeScript DOM, SQLite project folders, Electron desktop shell.
- World map place icons live in their own public repo: [oprn-worldmap-kit](https://github.com/MovieHolic-Plex/oprn-worldmap-kit).

## License

| Part | License |
|---|---|
| Editor and tools | [Sustainable Use License 1.0](LICENSE.md) + permissions for your games and outputs |
| Exported game player (runtime) | [MIT](LICENSE-RUNTIME.md) |
| Bundled art and sound | [OPRN Game Use License](ASSET-LICENSE.md) — free to use in your games |
| Third-party components | [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) |
| Names and logos | [TRADEMARKS.md](TRADEMARKS.md) |

**The games you make are yours** — sell them, share them, no royalties.
[OPRN PLAY](https://play.openrpgmaker.com/) hosts free, non-commercial games only: a game you sell or monetise elsewhere cannot also be hosted there.
Contributions are welcome under the [CLA](CLA.md).

OPRN Studio is not affiliated with RPG Maker, Gotcha Gotcha Games or KADOKAWA.
