# Upstream Reference

This plugin is the maintained AstrBot home for the EVA title generator on this server.

## Origin

The browser rendering path used by this plugin comes from the EVA title renderer lineage based on:

- upstream project: `itorr/eva-title`
- local reference repository previously kept on this machine: `eva-title-astrbot`

The local reference repository was used as a source mirror while the AstrBot plugin was being extracted and stabilized. The maintained source of truth is now this repository.

## Vendored Browser Assets

The plugin keeps the browser rendering assets it needs under `eva_title/browser_assets/`, including:

- `render.html`
- `make.js`
- `layouts.js`
- `transform-func.js`
- `runtime.js`
- `eva-matisse-classic-moji-list.js`
- `base-split.woff`
- `NotDefault.woff2`
- `SourceHanSerifSC-Heavy.woff2`
- `SourceHanSerif-LICENSE.txt`

These files are intentionally stored inside this repository so the AstrBot plugin can run without depending on a separate local reference checkout.
The Source Han Serif font is stored as WOFF2 to keep the GitHub source archive within AstrBot plugin market size limits while preserving browser-rendered glyph coverage.

## Local Adaptation Layer

This repository adds the AstrBot-specific pieces on top of the upstream browser assets:

- command parsing and plugin entrypoint
- style and color catalog loading
- single-request browser lifecycle orchestration
- help poster generation
- tests for parser, catalog, runtime import, and browser rendering

The main implementation lives in:

- `main.py`
- `eva_title/`
- `tests/`

## Maintenance Rule

When changing vendored browser assets:

1. record the reason in the commit message or task notes
2. keep the AstrBot-facing behavior documented in `README.md`
3. rerun the plugin test suite and any relevant visual checks

Do not reintroduce a second local source-of-truth repository for the same plugin unless there is a clear upstream sync workflow.
