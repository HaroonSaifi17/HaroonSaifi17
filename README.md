<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/cover-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/cover-light.svg">
  <img width="1200" alt="Mohd Haroon — product engineer. Masthead with a terminal card and a strip of real numbers: 1,205 contributions, 453 active days, 46 public repos, first commit 2021." src="assets/cover-light.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/record-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/record-light.svg">
  <img width="1200" alt="Chart: monthly contributions from 2022 to 2026 as a waveform, with PrepZone, MeowFi and ShotRunner marked at the months they started. Peak month February 2024 with 74 contributions." src="assets/record-light.svg">
</picture>

## Selected work

| № | Work | What it is |
|:--|:--|:--|
| 01 | **[MeowFi](https://www.haroonsaifi.dev/case-studies/meowfi-dapp)**<br>`DeFi · Monad · 2025` | Vault, pool and bribe surfaces for a live DeFi app. Moved on-chain reads into tRPC procedures — sixteen vault getters per request instead of a client-side RPC fan-out — and rebuilt multi-step wallet flows as `ResultAsync` pipelines with explicit approval, execution and failure stages. |
| 02 | **[PrepZone](https://prepzone.haroonsaifi.dev)**<br>`EdTech · live` | JEE/NEET exam engine, built alone across 18 months. Exam-aware paper generation by subject and difficulty, deterministic +4/−1 scoring, per-subject analytics. 175 commits, two repos, real students. |
| 03 | **[ReqQuest](https://reqquest.haroonsaifi.dev)**<br>`DevTools · live` | Browser API workbench for REST, GraphQL, WebSocket and SSE in one tabbed surface. tRPC and Supabase keep types intact from schema to UI; no desktop client's memory bill. |
| 04 | **[ContextLens](https://context-lens.haroonsaifi.dev)**<br>`LLM evaluation · live` | Runs every prompt three ways — no context, full context, retrieved context — then grounds the answer sentence by sentence, so a confident wrong answer can't pass for a right one. |
| 05 | **[ShotRunner](https://shotrunner.haroonsaifi.dev)**<br>`Media pipeline · live` | Ten stages from topic to finished video: fork-join TTS and visual branches, word-level subtitles, OCR and watermark QC gates, multiprocessed FFmpeg render. 75 videos across 13 niches. |

## Stack

```
~/stack
├── language   TypeScript · Python · Go · Rust · Solidity
├── surface    React · Angular · SvelteKit · Astro
├── server     Node · tRPC · FastAPI · Django · Hono
├── data       Postgres · MongoDB · Redis · Convex
├── chain      Viem · Wagmi · Ethers · Balancer V3
└── machine    Arch Linux · Neovim · Docker · Nginx
```

## Field notes

- `2026-05` **[Stop suffocating your AI agents: the context overload trap](https://www.haroonsaifi.dev/blog/you-are-using-ai-agents-wrong)**
- `2026-05` **[I wrote code by hand. Then AI got too good to ignore.](https://www.haroonsaifi.dev/blog/i-wrote-code-by-hand-then-ai-got-too-good-to-ignore)**
- `2026-01` **[How I learned coding: from an Android phone to an internship](https://www.haroonsaifi.dev/blog/how-i-start-my-journey)**
- `2025-07` **[Cursor is cool, but I'm sticking with Neovim](https://www.haroonsaifi.dev/blog/my-neovim-journey)**

## Elsewhere

[haroonsaifi.dev](https://www.haroonsaifi.dev) · [cv](./about/resume.md) · [linkedin](https://linkedin.com/in/haroonsaifi17) · [x](https://x.com/HaroonSaifi17_) · [leetcode](https://leetcode.com/u/HaroonSaifi17/) · [haroondev2@gmail.com](mailto:haroondev2@gmail.com)

---

> **Colophon.** Set in Anton, DM Sans and JetBrains Mono. The cover and the record are drawn from 1,205 real contribution events by `scripts/render.py` — no badges, no generator, no widgets. The chart is honest: the flat stretches are in it too.
