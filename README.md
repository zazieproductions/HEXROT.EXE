# HEXROT.EXE

[Open the browser preview on GitHub Pages](https://zazieproductions.github.io/HEXROT.EXE/)

[Open the Hackaday.io project page](https://hackaday.io/project/208031-hexrotexe-audio-file-fuzz-lab)

<p align="center"><strong>Corrupt the Format. Expose the Fault.</strong><br/>
A local-first audio-format research workstation for real bytes, deterministic variants, sandboxed decoders, and reproducible evidence.</p>

<div align="center">
  <img src="docs/diagrams/hero.svg" alt="HEXROT.EXE — local-first audio-format research workstation" width="100%"/>
</div>

<div align="center">
  <a href="#quickstart"><img alt="version 0.2.0" src="https://img.shields.io/badge/version-0.2.0-FF6B6B?style=flat-square&amp;labelColor=101713"/></a>
  <a href="#verification"><img alt="63 passed, 10 skipped" src="https://img.shields.io/badge/tests-63%20passed%20%2F%2010%20skipped-6EE7A8?style=flat-square&amp;labelColor=101713"/></a>
  <a href="#quickstart"><img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-5AC8F5?style=flat-square&amp;labelColor=101713"/></a>
  <a href="#quickstart"><img alt="Node 20.19+ or 22.12+" src="https://img.shields.io/badge/node-20.19%2B%20%7C%2022.12%2B-5AC8F5?style=flat-square&amp;labelColor=101713"/></a>
  <a href="#decoders--isolation"><img alt="Linux + macOS" src="https://img.shields.io/badge/platform-Linux%20%2B%20macOS-B99CFF?style=flat-square&amp;labelColor=101713"/></a>
  <a href="#license"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-F2C14E?style=flat-square&amp;labelColor=101713"/></a>
  <a href="#security-model"><img alt="no cloud, local first" src="https://img.shields.io/badge/cloud-none%20%C2%B7%20local--first-6EE7A8?style=flat-square&amp;labelColor=101713"/></a>
  <a href="#known-limitations"><img alt="research prototype" src="https://img.shields.io/badge/status-research%20prototype-FF6B6B?style=flat-square&amp;labelColor=101713"/></a>
</div>

> **HEXROT.EXE is not a malware-analysis appliance, an exploit generator, or a cloud service.**
> It reads actual files, records their binary structure and metadata, generates deterministic malformed variants, and compares real decoder process outcomes. A rejection, discrepancy, or crash is an **observation**, not proof of a vulnerability, memory corruption, code execution, or exploitability.

> [!WARNING]
> This checkout was verified locally on Linux x86_64 **without** `bubblewrap`, `ffmpeg`, or `sndfile-info`, so decoder execution and all eight integration tests were skipped here. The macOS `sandbox-exec` profile is implemented but **unverified on Apple Silicon**; `sandbox-exec` is deprecated by Apple. Use a disposable Linux VM for genuinely high-risk files.

---

## At a glance

| `0.2.0` | `73` | `63 / 10` | `26` | `3` | `16` | `7` |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| release | tests collected | passed / env-skipped | mutation strategies | decoder adapters | API endpoints | CI jobs configured |

| Plane | State in this checkout | What that means |
|---|---|---|
| <span style="color:#2fe58f">●</span> Backend core | **Verified** | `63 passed, 10 skipped`; parsers, large streamed uploads, range playback, 26 mutation strategies, full-list batch submission, batch skip reporting, API, storage, and reports exercised |
| <span style="color:#2fe58f">●</span> Frontend | **Verified** | `tsc --noEmit` clean; Vite production build `864.48 kB` (`482.02 kB` gzip) |
| <span style="color:#5fe6ff">●</span> Browser-only preview | **Implemented; not E2E-tested here** | In-browser parsing and real-time audio playback; no persistence, no mutation files, no decoder jobs |
| <span style="color:#ffb454">●</span> Decoder execution | **Gated, not exercised here** | Requires a passing sandbox self-test plus an allowlisted decoder; both absent in this container |
| <span style="color:#ffb454">●</span> Linux integration | **Code-complete, not run here** | All eight integration tests skipped because `bubblewrap` is unavailable |
| <span style="color:#ff5468">●</span> macOS / ARM64 | **Unverified** | Deny-by-default Seatbelt profile exists; no Mac was used in this revision |
| <span style="color:#2fe58f">●</span> CI matrix | **Observed on PR #11** | Seven workflow jobs passed on 2026-12-08, including the bubblewrap + FFmpeg job and its no-skip adversarial gate; this local container did not run them |

### How to read the color coding

| Swatch | Lane | Applies to |
|:--:|---|---|
| <span style="color:#2fe58f">●</span> | **Verified facts** | Source-backed behavior, tests, hashes, parsed fields, local build output |
| <span style="color:#5fe6ff">●</span> | **Interface & flow** | Browser modules, API endpoints, quickstart, operations |
| <span style="color:#b99cff">●</span> | **Transformation** | Architecture internals, mutation engine, data model |
| <span style="color:#ffb454">●</span> | **Evidence & interpretation** | Differential findings, triage, exports, confidence, caveats |
| <span style="color:#ff5468">●</span> | **Risk & execution** | Sandbox, guardrails, hard limits, threat model |

Diagrams use the same palette: **cyan** presentation, **green** verified local facts, **purple** deterministic transformation, **amber** evidence/interpretation, **red** execution/risk.

---

## Contents

| # | Section | # | Section |
|:--:|---|---|:--|
| 01 | <span style="color:#2fe58f">●</span> [What it is — and is not](#what-it-is) | 09 | <span style="color:#5fe6ff">●</span> [API reference](#api-reference) |
| 02 | <span style="color:#5fe6ff">●</span> [Quickstart](#quickstart) | 10 | <span style="color:#ff5468">●</span> [Security, limits & threat model](#security-model) |
| 03 | <span style="color:#b99cff">●</span> [Architecture](#architecture) | 11 | <span style="color:#2fe58f">●</span> [Verification & CI](#verification) |
| 04 | <span style="color:#5fe6ff">●</span> [The evidence pipeline](#workflow) | 12 | <span style="color:#5fe6ff">●</span> [Operations & troubleshooting](#operations) |
| 05 | <span style="color:#b99cff">●</span> [Mutation engine](#mutation) | 13 | <span style="color:#b99cff">●</span> [Repository map](#repository-map) |
| 06 | <span style="color:#ff5468">●</span> [Decoders & isolation](#decoders--isolation) | 14 | <span style="color:#b99cff">●</span> [Roadmap](#roadmap) |
| 07 | <span style="color:#ffb454">●</span> [Differential & triage](#differential--triage) | 15 | <span style="color:#ffb454">●</span> [Changelog](#changelog) |
| 08 | <span style="color:#ffb454">●</span> [Evidence exports](#evidence) | 16 | <span style="color:#2fe58f">●</span> [Glossary & references](#glossary) |

<details>
<summary><strong>Documentation map — where each claim comes from</strong></summary>

| Document | Purpose |
|---|---|
| [`docs/architecture.md`](docs/architecture.md) | Layer responsibilities, isolation, API surface |
| [`docs/adapters.md`](docs/adapters.md) | Decoder adapter rules, evidence, adding a tool |
| [`docs/fixtures.md`](docs/fixtures.md) | Seven generated fixtures and expected observations |
| [`docs/audit-0.2.0.md`](docs/audit-0.2.0.md) | v0.2.0 engineering audit (historical) |
| [`docs/verification-0.1.1.md`](docs/verification-0.1.1.md) | v0.1.1 local verification (historical) |
| [`docs/roadmap.md`](docs/roadmap.md) | Engineering roadmap and non-goals |
| [`SECURITY.md`](SECURITY.md) | Threat model, isolation caveats, disclosure |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Reproducibility and review requirements |
| [`docs/diagrams/`](docs/diagrams/) | Source and generator for every SVG in this README |

</details>

---

<a id="what-it-is"></a>
## 01 · What it is — and is not

### The design contract

1. **Real bytes only.** Parsing, hashing, mutation, and decoding operate on actual uploaded files. No fixture is substituted for a failed dependency.
2. **The original is immutable.** Every variant is written to a new UUID file; the original remains byte-identical and is retained for baseline comparison.
3. **Facts and interpretations are separate.** Raw chunk offsets, extracted metadata, and computed hashes are facts. URLs, path-like text, encoding anomalies, duplicate tags, and size anomalies are labeled **heuristics**.
4. **Execution is gated.** Decoder processes run only after an OS sandbox self-test passes, with fixed executables, fixed argument arrays, resource limits, and bounded output.
5. **Interpretation is conservative.** Acceptance, rejection, timeout, resource limit, signal termination, and infrastructure error are distinct outcomes.
6. **Local first.** No remote upload, telemetry endpoint, cloud key, or remote model call exists. The only upload target is the loopback API.

| HEXROT.EXE does | HEXROT.EXE does not |
|---|---|
| Parse RIFF/WAVE, AIFF/AIFC, FLAC metadata blocks, MP3/ID3 structures | Claim exhaustive format validation |
| Compute SHA-256 over exact file bytes | Treat a hash as a trust verdict |
| Record chunk offsets, declared vs actual lengths, trailing bytes | Execute embedded media content |
| Extract RIFF INFO, AIFF text, ID3/Vorbis fields, artwork fingerprints | Open URLs or paths found in metadata |
| Generate seeded malformed variants with an edit ledger | Generate exploit payloads or weaponized files |
| Run allowlisted decoders inside an OS sandbox | Accept arbitrary commands or executable paths |
| Compare observed decoder acceptance, properties, hashes, repeats | Prove memory corruption or exploitability |
| Rerun signal terminations and preserve reproduction evidence | Auto-publish findings or assign CVEs |
| Export JSON, Markdown, and escaped HTML evidence | Upload files to a cloud service |

---

<a id="quickstart"></a>
## 02 · Quickstart

### Requirements

| Component | Minimum | Notes |
|---|---|---|
| Node.js | `20.19+` or `22.12+` | Vite 7 requirement; verified on `22.22.3` |
| Python | `3.11+` | `3.11.2` used for the recorded run; `3.12` recommended |
| FFmpeg | optional | `ffmpeg` + `ffprobe` enable decode/probe adapters |
| libsndfile | optional | `sndfile-info` enables the libsndfile adapter |
| bubblewrap | Linux, required for execution | `bwrap`; unprivileged user + network namespaces must work |
| `sandbox-exec` | macOS, required for execution | Deprecated by Apple; experimental profile |
| Chromium | optional | Only for `scripts/ui_e2e.mjs` |

### Apple Silicon macOS

```sh
brew install node python@3.12 ffmpeg libsndfile
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
npm ci
python scripts/generate_fixtures.py
./scripts/run-local.sh
```

Open **<http://127.0.0.1:5173>** and press `Ctrl+C` to stop both services. The launcher refuses to start if `.venv` or `node_modules` is missing.

### Linux

```sh
# Node 22 LTS from nvm or nodejs.org. Older Ubuntu archives ship a Node that
# Vite 7 does not support; check `node --version` before continuing.
sudo apt-get update
sudo apt-get install -y python3-venv bubblewrap ffmpeg libsndfile1 sndfile-programs
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
npm ci
python scripts/generate_fixtures.py
./scripts/run-local.sh
```

> The Linux worker expects `bwrap` in `/usr/bin` or `/usr/local/bin` and `/usr/bin/python3` inside the sandbox. Unprivileged user and network namespaces must be permitted. System package directories stay readable; the host home does not. If the sandbox self-test fails, decoder execution stays disabled.

### Two-terminal alternative

```sh
# Terminal 1 — never bind this API to a public interface
source .venv/bin/activate
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

```sh
# Terminal 2
npm run dev -- --host 127.0.0.1
```

### Environment variables

| Variable | Default | Consumed by | Effect |
|---|---|---|---|
| `HEXROT_HOME` | `~/.hexrot` | backend | Private workspace root for SQLite and UUID files |
| `VITE_HEXROT_API` | `http://127.0.0.1:8000/api` | frontend build/dev | API base URL, baked at build time |
| `HEXROT_UI` | `http://127.0.0.1:5173` | `scripts/ui_e2e.mjs` | UI base URL |
| `HEXROT_API` | `http://127.0.0.1:8000/api` | `scripts/ui_e2e.mjs` | API base URL for assertions |
| `CHROMIUM` | `/usr/bin/chromium` | `scripts/ui_e2e.mjs` | Chromium executable |

### Ports & binding

| Port | Service | Binding | Exposure |
|---:|---|---|---|
| `5173` | Vite dev server | `127.0.0.1` via `--host` | Loopback only |
| `8000` | FastAPI | `127.0.0.1` | Loopback only; host/origin guard |

Do **not** bind `uvicorn` to `0.0.0.0`, reverse-proxy it, or expose it through a tunnel. Browser-origin checks are not authentication.

### First-run checklist

- [ ] `GET /api/health` returns `{"status":"online","version":"0.2.0",...}`.
- [ ] `isolation.available` is `true` before expecting decoder jobs. `false` is a safe refusal, not a crash.
- [ ] **Load Sample** imports `tests/fixtures/reference.wav` with SHA-256 `7a854dbf8865aa2f82e9f39cde4e0af812b053ce1bee077442cbf346c7ed6f1a`.
- [ ] **Autopsy** shows `RIFF → fmt → LIST → data`, `8,000 Hz`, mono, `16-bit`, `0.25 s`.
- [ ] **Mutator** with seed `42` and count `5` produces five files plus the original.
- [ ] **Decoder Lab** lists all three allowlisted adapters, selects installed ones, and disables unavailable tools.
- [ ] **Evidence** exports JSON, Markdown, or HTML and the session reopens after a restart.

With the backend connected, **Import File** always creates a new session with your own authorized input, and **Load Sample** creates a demo session from the fixture. In browser-only mode both stay in memory.

> **Browser-only mode** starts automatically when the API is unreachable. It fetches the bundled `reference.wav`, parses a bounded RIFF/AIFF subset in memory, and disables mutation, decoder, triage, and persistent export. It does not inspect FLAC/MP3 deeply and creates no SQLite session.

### Terminal keyboard layer

The interface is styled as a green-phosphor terminal, but every control is still a normal button, input, or link — the shortcuts are an accelerator, not a requirement.

| Shortcut | Action |
|---|---|
| `Ctrl`/`⌘` + `K` or `?` | Open the command palette (navigate modules, import, load sample, generate variants, run decoders, jump to exports) |
| `↑` `↓` / `↵` / `esc` | Move through palette commands, execute the highlighted one, or dismiss it |
| `` ` `` | Toggle the system console drawer (mirrors engine, session, and error events; no fabricated telemetry) |

Other touches that are purely presentational and change no behavior: a ~1 s boot sequence (click or press a key to skip), a CRT scanline/vignette overlay, and a status bar that shows `LINK::ESTABLISHED` once the local API answers. Scanlines, the sweep, and animations are disabled under `prefers-reduced-motion`.

---

<a id="architecture"></a>
## 03 · Architecture

<div align="center">
  <img src="docs/diagrams/architecture.svg" alt="Four-plane HEXROT.EXE architecture: browser, loopback API, core, OS sandbox" width="100%"/>
</div>

### Four planes, one trust boundary

| Plane | Components | Trust position | Can do | Cannot do |
|---|---|---|---|---|
| **01 Presentation** | React 19, Vite 7, seven modules | Untrusted display | Render text/hex, call loopback API, inspect a small subset in-browser | Read files directly, execute decoders, persist sessions in browser mode |
| **02 Local API** | FastAPI on loopback, request guard, job manager | Same user, no auth | Accept uploads, create sessions, start one job, export reports | Accept non-loopback hosts/origins, run concurrent jobs |
| **03 Core** | Stdlib parsers, Mutagen, mutation engine, SQLite, analysis, reports | Same user, unsandboxed | Parse bytes, extract tags, generate variants, persist evidence | Execute media content or reach the network |
| **04 Sandbox** | Supervisor + allowlisted decoders | Restricted worker | Execute one fixed decoder per process tree under rlimits | Reach the network/home, write outside `/tmp`, choose arbitrary argv |


### Stack

| Layer | Components | Version / role |
|---|---|---|
| Presentation | React, React DOM | `19.2.6` |
| Build | Vite, `@vitejs/plugin-react`, `vite-plugin-singlefile` | `7.3.7` / single-file production bundle |
| Language | TypeScript | `5.9.3`, strict |
| Styling | Tailwind CSS, `@tailwindcss/vite`, `clsx`, `tailwind-merge` | `4.1.17` |
| UI icons/fonts | `lucide-react`, IBM Plex Mono (monospace terminal UI) | Bundled locally |
| API | FastAPI, Pydantic, Uvicorn | `>=0.115`, `>=0.30` |
| Storage | Python `sqlite3` (WAL) | Standard library |
| Media metadata | Mutagen | `>=1.47` |
| Process sampling | psutil | `>=6` |
| Tests | pytest, httpx/TestClient, Playwright | `>=8`, `>=0.27`, `>=1.65` |

### Request lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor R as Researcher
    participant UI as Browser UI
    participant API as FastAPI / loopback
    participant DB as SQLite + workspace
    participant SUP as Sandbox supervisor
    participant DEC as Decoder

    R->>UI: Import an authorized file
    UI->>API: POST /api/sessions/upload (real bytes)
    API->>DB: Write UUID file (0600) + parse structure
    DB-->>API: Analysis + SHA-256
    API-->>UI: Session + file record

    R->>UI: Choose seed, strategies, count, limits
    UI->>API: POST /api/sessions/{id}/mutations
    API->>API: generate_batch() → SHA-256 dedup
    API->>DB: Persist variants + edit ledger + replay inputs
    API-->>UI: Files + manifest

    R->>UI: Select installed decoders and run
    UI->>API: POST /api/sessions/{id}/jobs
    API->>SUP: Spawn sandbox with fixed argv
    SUP->>DEC: exec with rlimits
    DEC-->>SUP: stdout/stderr + exit or signal
    SUP-->>API: JSON envelope with true wait status
    API->>DB: Persist run observation
    UI->>API: Poll job progress (700 ms)
    API-->>UI: completed / total executions
```

### Data model

```mermaid
erDiagram
    SESSIONS ||--o{ FILES : contains
    SESSIONS ||--o{ JOBS : queues
    FILES ||--o{ RUNS : "is tested by"
    JOBS ||--o{ RUNS : records
    RUNS ||--o{ TRIAGE : "may be re-tested by"

    SESSIONS {
        TEXT id PK
        TEXT name
        TEXT created_at
    }
    FILES {
        TEXT id PK
        TEXT session_id FK
        TEXT name
        TEXT path
        TEXT kind
        TEXT analysis
        TEXT mutation
    }
    JOBS {
        TEXT id PK
        TEXT session_id FK
        TEXT status
        INTEGER total
        INTEGER completed
        TEXT config
        TEXT error
    }
    RUNS {
        TEXT id PK
        TEXT job_id FK
        TEXT file_id FK
        TEXT decoder
        TEXT result
    }
    TRIAGE {
        TEXT id PK
        TEXT run_id FK
        TEXT result
    }
```

### Storage layout

```text
~/.hexrot/                          # HEXROT_HOME; created 0700
├── research.sqlite3                # WAL index: sessions, files, jobs, runs, triage
├── research.sqlite3-wal
├── research.sqlite3-shm
└── <session-uuid>/                 # 0700
    ├── <file-uuid>                 # 0600, raw bytes, name never used as a path
    ├── <file-uuid>
    └── ...
```

- API callers pass **session IDs and file IDs**, never filesystem paths.
- `clean_name()` strips directories, control characters, and length overruns.
- SQLite stores analysis and mutation records as JSON; raw bytes stay in UUID files.
- Reports replace the absolute workspace root with `<WORKSPACE>`.

### Why this shape

| Decision | Reason | Cost |
|---|---|---|
| Local SQLite over a server database | Single-user research workflow; zero network surface | No concurrent multi-user access |
| In-process parsers | Precise byte offsets and direct file reads | Malicious media may attack Python/Mutagen outside the sandbox |
| Decoder sandbox separate from backend | Limits blast radius of media decoders | Two isolation implementations to maintain |
| Fixed adapter allowlist | Removes command-injection and PATH-trust classes | Adding a tool requires source changes |
| JSON as canonical evidence | One schema renders all formats; easy to diff | Large bundles; no binary attachments |
| Browser fallback parser | Useful preview when backend is absent | Deliberately narrower than the real parser |

---

<a id="workflow"></a>
## 04 · The evidence pipeline

<div align="center">
  <img src="docs/diagrams/workflow.svg" alt="Eight-stage HEXROT.EXE pipeline from import to evidence export" width="100%"/>
</div>

### Reproducible workflow

| # | Stage | Action | Endpoint / UI | Artifact |
|:--:|---|---|---|---|
| 01 | **Import** | Load the generated fixture or an authorized file | `POST /api/sessions/upload` or **Import File** | Session + original file |
| 02 | **Autopsy** | Inspect hash, chunk map, real-time playback, and the byte-synced playhead | **Autopsy** | Analysis JSON + playback position |
| 03 | **Metadata** | Extract tags with offsets; review labeled heuristics | **Metadata** | Metadata fields + artwork hashes |
| 04 | **Mutate** | Generate seeded variants from the immutable original | `POST /api/sessions/{id}/mutations` | Variant files + edit ledger |
| 05 | **Decode** | Run allowlisted tools inside the gated sandbox | `POST /api/sessions/{id}/jobs` | Runs with exit/signal, logs, limits |
| 06 | **Compare** | Inspect acceptance matrix and repeated-run consistency | `GET /api/sessions/{id}/differential` | Findings per file |
| 07 | **Triage** | Rerun a real signal termination, test the original, drop edits | `POST /api/sessions/{id}/runs/{run_id}/triage` | Reproduction record |
| 08 | **Export** | Preserve and reopen the session | `GET /api/sessions/{id}/report?format=...` | JSON / Markdown / HTML |

### The canonical demo path

```text
Import reference.wav
  → SHA-256 7a854dbf…ed6f1a
  → RIFF (container), fmt (PCM 8 kHz mono 16-bit), LIST/INFO, data (0.25 s)
  → seed 42, count 5, default strategy cycle
  → 5 variants: header_boundary, chunk_length, truncation, signature, trailing
  → select installed decoders (ffmpeg, ffprobe, sndfile-info)
  → job total = 6 files × N decoders × repeats
  → differential matrix + logs
  → export JSON/MD/HTML
```


<details>
<summary><strong>The seven deterministic fixtures</strong></summary>

| Fixture | Expected observation |
|---|---|
| `reference.wav` | RIFF/WAVE, `fmt `, `LIST/INFO`, `data`; 8 kHz mono PCM, 0.25 s, three INFO fields, no parser warning |
| `reference.aiff` | FORM/AIFF with `COMM`, `NAME`, `SSND`; 8 kHz mono PCM, 0.25 s |
| `inconsistent_length.wav` | Data chunk declares 512 more bytes than are available |
| `truncated.wav` | Container and data chunk extend past the shortened file |
| `extension_mismatch.mp3` | RIFF/WAVE magic with an `.mp3` extension |
| `duplicate_info.wav` | Two `INAM` INFO fields; duplicate-metadata heuristic |
| `trailing_bytes.wav` | 21 bytes following the declared RIFF container |

All contain harmless synthesized PCM or text. Expectations are asserted by `tests/unit/test_parsers.py`. See [`docs/fixtures.md`](docs/fixtures.md).

</details>

### Workflow guarantees

| Guarantee | Implementation |
|---|---|
| Original never modified | Variants are separate UUID files; baseline uses the original |
| Same inputs produce same bytes | `random.Random(f"{seed}:{index}:{strategy}")` + deterministic edit order |
| Every edit is inspectable | Offset, old/new length, 128-byte preview, before/after SHA-256 |
| Unsupported strategy fails loudly | `MutationError` → HTTP `422`, never a silent no-op |
| Cancel is real | Cancel event + `SIGKILL` to the active process group; job status `canceled` |
| Progress is not simulated | `completed / total` counts persisted decoder executions |

### Screenshots

<div align="center">
  <img src="docs/screenshots/autopsy.png" alt="File Autopsy screen with chunk map, hex viewer, metadata preview, and SHA-256" width="82%"/>
  <br/>
  <sub><strong>File Autopsy</strong> — real fixture, four parsed regions, live playback strip, and the default <code>data</code> region highlighted in the hex viewer. Captured from this build against a live local engine.</sub>
</div>

<div align="center">
  <img src="docs/screenshots/mutator.png" alt="Mutation engine showing five generated variants, each with seed, strategy, and per-variant actions" width="82%"/>
  <br/>
  <sub><strong>Mutation engine</strong> — seed <code>42</code>, default five-strategy cycle: boundary, chunk length, truncation, signature, trailing. Every variant starts from the unchanged original.</sub>
</div>

<div align="center">
  <img src="docs/screenshots/decoder-lab.png" alt="Decoder Lab showing execution configuration, three decoders, worker isolation status, and job state" width="82%"/>
  <br/>
  <sub><strong>Decoder Lab</strong> — the <em>disabled</em> path, captured on a host with no <code>bubblewrap</code>: adapters report not-installed, isolation is refused with its reason, and execution stays disabled rather than falling back to an unsandboxed run. On a machine with the sandbox installed the same panels show three available adapters, a passing self-test, live job progress, and per-file accept/reject observations.</sub>
</div>

<div align="center">
  <img src="docs/screenshots/mobile.png" alt="Mobile viewport of the HEXROT.EXE workstation" width="38%"/>
  <br/>
  <sub><strong>Responsive layout</strong> — 390 px viewport; modules become a horizontal rail and the hex viewer splits offsets from bytes.</sub>
</div>

<sub>All four captures were regenerated on 2026-12-08 from this revision against a live loopback engine. The decoder view is intentionally the safe disabled path: no sandbox or decoder was installed in the capture environment.</sub>

---

<a id="mutation"></a>
## 05 · Mutation engine

The engine applies **seeded, bounded byte edits to a copy** of the original. It does not append exploit payloads, run fuzzers, or mutate the stored original.

```mermaid
flowchart LR
    classDef original fill:#123024,stroke:#6EE7A8,color:#E9F2EB
    classDef transform fill:#241B3A,stroke:#B99CFF,color:#E9F2EB
    classDef gate fill:#332A14,stroke:#F2C14E,color:#E9F2EB
    classDef output fill:#0F2B36,stroke:#5AC8F5,color:#E9F2EB

    O["Original bytes<br/>SHA-256 pinned"]:::original
    A["Parsed analysis<br/>format + chunks"]:::original
    S["Seed + strategy + index"]:::transform
    E["Editor<br/>replace(offset, len, bytes)"]:::transform
    L["Edit ledger<br/>offsets · lengths · hashes · previews"]:::transform
    D{"Deduplicate?"}:::gate
    V["Variant file<br/>+ reproduction_inputs"]:::output
    X["Skip identical output"]:::gate

    O --> E
    A --> E
    S --> E
    E --> L
    E --> D
    D -->|"new hash"| V
    D -->|"seen hash"| X
```

### Strategy matrix

| Strategy | Gate | Field / operation | Purpose |
|---|---|---|---|
| `header_boundary` | WAV/AIFF/FLAC/MP3 | Container or tag size → `0`, `1`, `0xFFFFFFFF`, max block/syncsafe | Header boundary handling |
| `chunk_length` | WAV/AIFF/FLAC | Chunk/block declared size → maximum | Declared-vs-actual divergence |
| `truncation` | any | Cut the tail by up to ~⅓ of file length | Short-read and truncated-container handling |
| `duplicate_metadata` | WAV with `LIST/INFO` | Duplicate the first INFO field; fix RIFF/LIST sizes | Duplicate-tag heuristics |
| `metadata_value` | WAV with `LIST/INFO` | Replace first field value with empty or `A × N` (bounded) | Empty/oversized metadata |
| `invalid_encoding` | MP3 with ID3v2 text frame | Set text-encoding marker to `0xFF` | Invalid encoding handling |
| `signature` | any | Replace first up to 4 bytes with `XROT` | Container-signature mismatch |
| `trailing` | any | Append 24 seeded bytes | Bytes outside declared container |
| `chunk_order` | any with ≥2 adjacent chunks | Swap the first two adjacent chunks | Order-dependent parsing |
| `seeded_bytes` | any with chunks | Flip one seeded bit in a selected region | Region-targeted bit flip |
| `boundary_min` | WAV/AIFF/FLAC | Chunk or block size → `0` | Zero-length structure |
| `boundary_max` | WAV/AIFF/AIFC | Container size → `4 × file length` (capped) | Oversized declared container |
| `boundary_off_by_one` | WAV/AIFF/AIFC | Chunk size → `actual ± 1` | Off-by-one length handling |
| `zero_length_field` | WAV `fmt` / MP3 ID3 | `fmt` chunk size or ID3 tag size → `0` | Zero-length declared field |
| `max_syncsafe` | MP3 with ID3v2 | Tag size → `0x0FFFFFFF` | Max valid syncsafe integer |
| `negative_duration` | WAV `fmt` / AIFF `COMM` | Sample rate or frame count → `0` | Impossible/undefined duration |
| `fmt_codec_confusion` | WAV `fmt` | `wFormatTag` → IEEE float / A-law / µ-law / IMA ADPCM / MP3 | Codec dispatch vs unchanged payload |
| `fmt_block_align_zero` | WAV `fmt` | `nBlockAlign` → `0` | Decoder block-size division |
| `fmt_short_declared` | WAV `fmt` | Declared `fmt` size → `12` while 16 fields remain | Short-read and next-chunk boundary |
| `channel_count_zero` | WAV `fmt` / AIFF `COMM` | Channel count → `0` | Empty channel map / division |
| `id3_frame_overflow` | MP3 ID3v2 | Frame size → beyond its containing tag | Frame bounds arithmetic |
| `id3_unsync_flag` | MP3 ID3v2 | Toggle unsynchronisation flag without re-encoding | Unsync decode path |
| `flac_streaminfo_extreme` | FLAC `STREAMINFO` | Rate, channels, bits, samples → maxima | Duration and buffer arithmetic |
| `flac_last_block_clear` | FLAC metadata | Clear last-metadata-block flag | Metadata/audio frame boundary |
| `aifc_compression_confusion` | AIFC `COMM` | Compression 4CC → `sowt` / `fl32` / `fl64` / `ima4` / `NONE` | Codec dispatch vs unchanged payload |
| `mp3_frame_header_scrub` | MP3 audio frames | Corrupt bitrate/sample-rate header bits | Frame header validation and resync |

> The ten decoder-facing experiments change only bounded header or metadata fields; they do not append payloads. Each requires the corresponding container structure and is deterministic from the same `(seed, index, strategy)` inputs. An inapplicable combination is reported, not silently dropped.

Default cycle: `header_boundary → chunk_length → truncation → signature → trailing`.

### Determinism & replay

```python
rng = random.Random(f"{seed}:{index}:{strategy}")
```

Every history record contains:

```json
{
  "strategy": "chunk_length",
  "seed": 42,
  "index": 1,
  "region": "any",
  "size_limit": null,
  "metadata_size": 8192,
  "edits": [
    {
      "offset": 40,
      "old_length": 4,
      "new_length": 4,
      "before_hex": "64000000",
      "after_hex": "ffffffff",
      "before_sha256": "…",
      "after_sha256": "…",
      "preview_truncated": false,
      "description": "Inflate data declared chunk size"
    }
  ],
  "original_sha256": "…",
  "original_size": 4144,
  "sha256": "…",
  "result_size": 4144,
  "format": "WAV",
  "reproducible": true,
  "reproduction_inputs": {
    "seed": 42,
    "strategy": "chunk_length",
    "index": 1,
    "region": "any",
    "size_limit": null,
    "metadata_size": 8192,
    "original_sha256": "…"
  }
}
```

### Batch semantics

| Rule | Behavior |
|---|---|
| Count | `1…50` variants per request |
| Strategy cycling | `strategies[index % len(strategies)]` |
| Dedup | Default `true`; skips outputs identical to the original or any earlier output |
| Return count | Always attempts `count` generations; may return fewer after dedup or unsupported combinations |
| Size limit | `max_file_size` is optional; `null` leaves generated variants uncapped |
| Metadata limit | `metadata_size` is `0…65,536` bytes |
| Region filter | Only `seeded_bytes` uses a named chunk/region |
| Failure mode | Every inapplicable attempt is returned in `manifest.skipped` with its index, strategy, and reason. A batch that generates nothing returns HTTP `422` with the reasons instead of an empty success. |

### Manifest returned by the API

```json
{
  "session_id": "…",
  "seed": 42,
  "count_requested": 5,
  "count_generated": 5,
  "deduplicated": true,
  "strategies": ["header_boundary", "chunk_length", "truncation", "signature", "trailing"],
  "max_file_size": null,
  "metadata_size": 8192,
  "region": "any",
  "original_sha256": "…",
  "output_hashes": ["…", "…", "…", "…", "…"],
  "skipped": [
    {"index": 0, "strategy": "invalid_encoding", "reason": "An ID3v2 text frame is required"}
  ]
}
```

### Intentional limits

- The edit preview is **128 bytes**; large edits are represented by full output bytes plus before/after SHA-256. Triage refuses lossy replay when any preview was truncated.
- Two strategies require a RIFF `LIST/INFO`; one requires an ID3v2 text frame. The decoder-facing experiments require their respective WAV, AIFC, FLAC, or ID3v2 structures. Inapplicable attempts are reported in `manifest.skipped`; a batch that produces nothing returns `422`.
- The engine performs **no** structure-aware repair: malformed is the point.
- Mutation does not imply a decoder will crash. Most malformed inputs are rejected cleanly.

---

<a id="decoders--isolation"></a>
## 06 · Decoders & isolation

### Compatibility matrix

| Adapter | Actual operation | Output evidence | Availability | Important caveat |
|---|---|---|---|---|
| **FFmpeg** | Decodes first audio stream with `-f hash -hash sha256` | Exit/signal, bounded stderr, decoded-stream SHA-256 | Optional `ffmpeg` | Uses FFmpeg libraries; not independent from ffprobe |
| **ffprobe** | Reads stream/format properties as JSON | Exit/signal, bounded JSON, channels, sample rate, duration | Optional `ffprobe` | Acceptance is process exit; fields may be absent |
| **libsndfile** | Runs `sndfile-info` on the input | Exit/signal, bounded text, channels, sample rate, duration | Optional `sndfile-info` | Inspector only; no decoded-output hash; can exit `0` on failure |

> FFmpeg and ffprobe are **not independent decoder implementations**. A disagreement between them is evidence of a parser/reporting difference, not two independent confirmations. `sndfile-info` inspects headers and does not produce a comparable decoded-output hash.

### The gate

```mermaid
flowchart TD
    classDef gate fill:#332A14,stroke:#F2C14E,color:#E9F2EB
    classDef risk fill:#3A1A1D,stroke:#FF6B6B,color:#E9F2EB
    classDef ok fill:#123024,stroke:#6EE7A8,color:#E9F2EB
    classDef info fill:#0F2B36,stroke:#5AC8F5,color:#E9F2EB

    H["GET /api/health"]:::info --> S{"Sandbox self-test"}:::gate
    S -->|"fail"| OFF["Execution disabled<br/>503 on job start"]:::risk
    S -->|"pass"| I{"Decoder allowlisted<br/>and available?"}:::gate
    I -->|"no"| REJ["422: unavailable decoder"]:::risk
    I -->|"yes"| L{"files × decoders × repeats ≤ 300?"}:::gate
    L -->|"no"| LIM["422: job too large"]:::risk
    L -->|"yes"| RUN["One job at a time"]:::ok
    RUN --> SUP["Supervisor sets rlimits"]:::info
    SUP --> DEC["Decoder process"]:::risk
    DEC --> OBS["Persisted observation"]:::ok
```

### Isolation comparison

| Control | Linux — bubblewrap | macOS — `sandbox-exec` |
|---|---|---|
| Namespaces | `--unshare-all`, explicit user + network namespaces | Seatbelt profile, no namespaces |
| Network | Network namespace, loopback unreachable | No network permission granted |
| Host home | Not mounted | Not granted by profile |
| System reads | Read-only `/usr`, `/lib`, `/lib64`, `/bin`, loader links | `/usr`, `/System`, `/dev/null`, `/dev/random`, `/dev/urandom` |
| Input | One read-only bind at `/input/audio` | Literal path read grant |
| Writes | 16 MiB private tmpfs at `/tmp` | `/dev/null` only |
| Processes | `--die-with-parent`, `--new-session`; no nested user namespaces | `process-fork` not granted globally; interpreter + decoder exec only |
| Environment | `--clearenv`; `PATH` and `HOME` only | Inherited launch environment, profile-restricted |
| Self-test | `bwrap … /usr/bin/true` | `sandbox-exec … /usr/bin/true` |
| Verification | **Not exercised here** | **Not verified on Apple Silicon** |

<div align="center">
  <img src="docs/diagrams/trust-boundary.svg" alt="Trust boundary between the host backend and the sandboxed decoder worker" width="100%"/>
</div>

### Resource controls

| Control | Enforced value | Kind |
|---|---|---|
| Wall-clock timeout | `0.25–30 s` (default `5 s`) | Sampled loop + `SIGKILL` process group |
| Address space | `128–2048 MB` (default `1024 MB`) | `RLIMIT_AS` (Linux); sampled tree RSS on macOS |
| CPU seconds | `ceil(timeout) + 1` | `RLIMIT_CPU` |
| File size | `1 MiB` | `RLIMIT_FSIZE` |
| Open files | `64` | `RLIMIT_NOFILE` |
| Core dumps | `0` | `RLIMIT_CORE` |
| Process count | `512` per real UID | `RLIMIT_NPROC` |
| Process tree | `32` processes | 20 ms sampled monitor |
| Memory/CPU tree | `resource_exceeded` at limit; differential flags >80% RSS | Sampled, not cgroup quota |
| Output | `64 KiB` stdout + `64 KiB` stderr | Supervisor buffers |
| Concurrency | `1` job | `JobManager` lock |

Limits are applied by the **in-sandbox supervisor before exec**, not through Python `preexec_fn` in API worker threads (which can deadlock with threads). Sampling is monitoring, not enforcement: `RLIMIT_*` values are hard per process, while aggregate RSS/CPU tree checks can miss peaks between polls. Darwin aliases `RLIMIT_AS` to the unimplemented `RLIMIT_RSS` and rejects the call, so on macOS the sampled process-tree RSS ceiling is the only memory bound.

### Why signal status matters

A shell reports a signal-killed child as exit code `139`. That does **not** prove `SIGSEGV`. HEXROT.EXE runs a supervisor **inside** the sandbox so `waitpid` preserves the true status:

```json
{"returncode": -11, "stdout": "...", "stderr": "...", "stdout_truncated": false, "stderr_truncated": false}
```

The host records `abnormal: true`, `signal: 11`, and keeps `exit_code: -11`. A normal nonzero exit, timeout, cancellation, resource-limit signal, or sandbox infrastructure error is classified separately.

---

<a id="differential--triage"></a>
## 07 · Differential & triage

### What the comparison actually checks

| Signal | Classification | Meaning |
|---|---|---|
| One decoder accepts, another rejects | `Parser discrepancy` | Observed parser divergence; not a vulnerability |
| All decoders reject | `Expected rejection` | A malformed file was rejected; this is a normal outcome |
| Accepted decoders report different channels | `Parser discrepancy` | Reported property divergence |
| Accepted decoders report different durations (> 1 ms) | `Parser discrepancy` | Reported duration divergence |
| Accepted decoders produce different decoded hashes | `Parser discrepancy` | Decoded output divergence |
| Timeout, resource flag, or RSS > 80% of limit | `Resource anomaly` | Resource pressure, not exploitability |
| Signal termination | `Unconfirmed security concern` | Needs triage; still not proof of exploitability |
| Signal termination reproduced twice | `Reproducible crash` | Repeatable observation, not a CVE |
| Repeated runs differ for the same decoder | `Parser discrepancy` | Non-deterministic or stateful behavior |

### Job lifecycle

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> running: worker thread starts
    running --> completed: all executions persisted
    running --> canceled: cancel event or SIGKILL
    running --> failed: unhandled exception
    queued --> interrupted: backend restart
    running --> interrupted: backend restart
    completed --> [*]
    canceled --> [*]
    failed --> [*]
    interrupted --> [*]
```

On startup, any `queued` or `running` job from a previous process is marked `interrupted` with a recorded error. Progress is `completed / total`; cancel sets the event and kills the active process group.

### Crash triage flow

```mermaid
flowchart TD
    classDef risk fill:#3A1A1D,stroke:#FF6B6B,color:#E9F2EB
    classDef gate fill:#332A14,stroke:#F2C14E,color:#E9F2EB
    classDef ok fill:#123024,stroke:#6EE7A8,color:#E9F2EB
    classDef info fill:#0F2B36,stroke:#5AC8F5,color:#E9F2EB

    A["Run result abnormal<br/>signal observed"]:::risk --> B{"Another job active?"}:::gate
    B -->|"yes"| W["409 — wait"]:::gate
    B -->|"no"| C["Rerun same input twice"]:::risk
    C --> D["Run original baseline"]:::info
    D --> E{"Both repeats same signal?"}:::gate
    E -->|"no"| N["reproducible: false"]:::gate
    E -->|"yes"| F{"Input is a mutation<br/>with edits?"}:::gate
    F -->|"no"| G["Record reproduction<br/>no minimization"]:::ok
    F -->|"yes"| H{"≤ 20 edits and<br/>no truncated previews?"}:::gate
    H -->|"no"| S["Record skip reason"]:::gate
    H -->|"yes"| I["Drop one edit at a time<br/>rerun candidate"]:::risk
    I --> J["critical_edits where<br/>the signal disappears"]:::ok
    J --> K["Persist triage evidence<br/>command + versions + limits"]:::ok
```

### Current triage record

| Field | Meaning |
|---|---|
| `reproducible` | Both reruns are abnormal with the **same observed signal** |
| `original_run` | The full original observation, including invocation and limits |
| `repeats` | Two fresh executions of the same file/decoder/limits |
| `baseline` | Execution of the unchanged original |
| `mutation` | Edit ledger copied from the variant |
| `reproduction` / `reproduction_command` | Input path redacted to `<INPUT>`; shell-joined display |
| `minimization` | Bounded `single_edit_drop` result, or a documented skip |
| `decoder_version`, `exit_status`, `signal` | Tool and termination provenance |
| `resource_exceeded`, `is_resource_limit` | Distinguishes limit termination from a parser signal |
| `note` | Explicit “observation, not proof” warning |

> **Delta-drop scope (0.2.0 / current revision):** at most 20 edits, one edit dropped per candidate, and no replay when any edit preview exceeded 128 bytes. It is **not** full `ddmin`, does not explore subsets, and does not produce debugger stack traces or exploitability analysis. A “critical” edit is a candidate contributor, not a root cause.

### Reading the verdict ladder

| Level | Evidence | Permitted claim |
|:--:|---|---|
| 1 | File parsed; warnings recorded | “The parser observed X at offset Y.” |
| 2 | Decoder rejects malformed input | “This decoder rejected the input.” |
| 3 | Decoders disagree | “Observed parser discrepancy under these versions and limits.” |
| 4 | Signal termination | “The decoder terminated by signal N in this environment.” |
| 5 | Signal reproduced twice | “The signal is reproducible with this input and limits.” |
| 6 | Edit removal changes outcome | “This edit is a contributing candidate.” |
| — | Anything beyond | **Not asserted by this tool.** |

---

<a id="evidence"></a>
## 08 · Evidence exports

### Formats

| Format | Content | Best for | Notes |
|---|---|---|---|
| **JSON** | Canonical `hexrot-evidence-v1` bundle | Machine analysis, archival, diffing | Most complete; includes configs, edits, logs, triage, environment |
| **Markdown** | Narrative report rendered from JSON | Review, issue comments, lab notes | Includes file facts, warnings, metadata, observations, findings |
| **HTML** | Self-contained escaped report | Sharing a readable snapshot | Markdown is HTML-escaped inside `<pre>`; no active content |

Every export sets `Content-Disposition: attachment; filename="hexrot-evidence.<format>"`.

### Bundle schema

```text
hexrot-evidence-v1
├── schema
├── exported_at
├── session                 {id, name, created_at}
├── environment             {platform, architecture, python, isolation, decoders}
├── files[]                 {id, name, kind, analysis, mutation}
│   ├── analysis            format, size, sha256, magic, facts, chunks,
│   │                       metadata, artwork, warnings, heuristics
│   └── mutation            strategy, seed, index, edits, reproduction_inputs
├── jobs[]                  {id, status, total, completed, config, error}
├── runs[]                  {decoder, result{exit, signal, accepted, logs, limits}}
├── differential[]          {file_id, filename, findings[], runs[]}
├── triage[]                {run_id, reproducible, repeats, baseline, minimization}
├── confidence              {process_observations, security_interpretation}
└── limitations[]           explicit scope reminders
```

### Redaction & privacy

| Item | Included in export? | Note |
|---|---|---|
| File bytes | No | Only hashes, sizes, parsed facts, metadata text |
| Host workspace path | Redacted | Replaced with `<WORKSPACE>` |
| Sandbox input path | Redacted | `<INPUT>` in invocation/reproduction |
| Metadata from the file | **Yes** | It is evidence; may contain sensitive strings |
| Decoder stderr | **Yes, bounded** | May echo paths or input content |
| Tool versions | Yes | Reproducibility provenance |
| Absolute system paths | Sometimes | Invocation may include executable locations |

Review exports before sharing. A report can contain hostile metadata, URLs, or private strings copied from the input.

### Reopening

Sessions live in SQLite under `HEXROT_HOME`. Restarting the API does not lose files, jobs, runs, or triage. The UI remembers the last session in `localStorage`, falling back to the newest session; if none exists it creates a demo session from the fixture.

---

<a id="api-reference"></a>
## 09 · API reference

Base URL: `http://127.0.0.1:8000/api`. All responses are JSON unless a file/report is returned.

### Endpoints

| # | Method | Path | Purpose | Key input | Errors |
|:--:|---|---|---|---|---|
| 1 | `GET` | `/health` | Status, version, isolation, decoders, limits | — | — |
| 2 | `GET` | `/sessions` | List up to 100 sessions | — | — |
| 3 | `POST` | `/sessions/demo` | Create a session from `tests/fixtures/reference.wav` | — | `503` fixture missing |
| 4 | `POST` | `/sessions/upload` | Stream a real file (multipart `file`) | No application-level size cap | `400` empty |
| 5 | `GET` | `/sessions/{sid}` | Session + files + jobs + runs + triage | — | `404` |
| 6 | `GET` | `/sessions/{sid}/files/{fid}/bytes` | Base64 bytes at offset | `offset ≥ 0`, `length 1–4096` | `404`, `422` |
| 7 | `GET` | `/sessions/{sid}/files/{fid}/compare` | Offset-aligned original vs variant | `offset`, `length` | `404` |
| 8 | `GET` | `/sessions/{sid}/files/{fid}/download` | Download a file | — | `404` |
| 9 | `GET` | `/sessions/{sid}/files/{fid}/media` | Stream audio with byte-range seeking | Optional `Range: bytes=…` | `404`, `416` |
| 10 | `POST` | `/sessions/{sid}/mutations` | Generate seeded variants; inapplicable attempts are listed in the manifest | `count`, `seed`, `strategies`, optional output ceiling | `422` unknown strategy, output limit, or no generatable variant |
| 11 | `POST` | `/sessions/{sid}/jobs` | Start one decoder job | `file_ids`, `decoders`, `timeout_seconds`, `memory_mb`, `repeats` | `409`, `422`, `503` |
| 12 | `GET` | `/jobs/{job_id}` | Job status + active worker PID | — | `404` |
| 13 | `POST` | `/jobs/{job_id}/cancel` | Cancel the active job | — | `404`, `409` |
| 14 | `GET` | `/sessions/{sid}/differential` | Comparison matrix | — | `404` |
| 15 | `POST` | `/sessions/{sid}/runs/{run_id}/triage` | Reproduce and minimize | — | `404`, `409`, `422` |
| 16 | `GET` | `/sessions/{sid}/report` | Evidence export | `format=json\|md\|html` | `404`, `422` |

### Request models

<details>
<summary><code>MutationRequest</code> defaults & bounds</summary>

| Field | Default | Bounds |
|---|---|---|
| `count` | `5` | `1–50` |
| `seed` | `42` | `0–2³²−1` |
| `strategies` | 5-strategy default cycle | `1–26` names (derived from `STRATEGIES`), all in `STRATEGIES` |
| `max_file_size` | `null` | `null` for no ceiling, or an integer ≥ 1 byte |
| `metadata_size` | `8192` | `0–65,536` |
| `region` | `any` | string ≤ 100 chars; used by `seeded_bytes` |
| `deduplicate` | `true` | boolean |

The list cap is `len(STRATEGIES)`, so it always matches `GET /api/health` → `limits.strategies` and the full advertised list can be submitted in one batch. Set `count` to at least the list length to attempt every strategy.

</details>

<details>
<summary><code>JobRequest</code> defaults & bounds</summary>

| Field | Default | Bounds |
|---|---|---|
| `file_ids` | all session files | ≤ 51 IDs, de-duplicated |
| `decoders` | `["ffmpeg","ffprobe"]` | `1–3` installed allowlisted IDs |
| `timeout_seconds` | `5` | `0.25–30` |
| `memory_mb` | `1024` | `128–2048` |
| `repeats` | `1` | `1–5` |
| Job size | — | `files × decoders × repeats ≤ 300` |

</details>

### Examples

```sh
# Health and inventory
curl -s http://127.0.0.1:8000/api/health | python -m json.tool

# Create the genuine fixture session
curl -s -X POST http://127.0.0.1:8000/api/sessions/demo | python -m json.tool

# Upload an authorized file
curl -s -X POST http://127.0.0.1:8000/api/sessions/upload \
  -F "file=@tests/fixtures/reference.wav" | python -m json.tool

# Generate five deterministic variants
curl -s -X POST "http://127.0.0.1:8000/api/sessions/<SID>/mutations" \
  -H 'Content-Type: application/json' \
  -d '{"count":5,"seed":42,"strategies":["header_boundary","chunk_length","truncation","signature","trailing"],"deduplicate":true}' \
  | python -m json.tool

# Run installed decoders (requires a passing sandbox self-test)
curl -s -X POST "http://127.0.0.1:8000/api/sessions/<SID>/jobs" \
  -H 'Content-Type: application/json' \
  -d '{"decoders":["ffmpeg"],"timeout_seconds":5,"memory_mb":1024,"repeats":1}' \
  | python -m json.tool

# Export evidence
curl -s "http://127.0.0.1:8000/api/sessions/<SID>/report?format=md" -o evidence.md
```

### Network guard

| Check | Accepted | Rejected |
|---|---|---|
| `Host` header | `127.0.0.1`, `localhost`, `[::1]`, empty, `testserver` | Anything else → `403` |
| Client address | `127.0.0.1`, `::1`, `testclient` | Anything else → `403` |
| Browser `Origin` | `http(s)://localhost\|127.0.0.1\|[::1]` with optional port | Anything else → `403` |
| CORS methods | `GET`, `POST` | Other methods |
| CORS credentials | Disabled | — |
| Request body | ≤ 1 MiB for non-upload POSTs; uploads are streamed without an application-level size cap | `413` applies to oversized non-upload POSTs |

The service has **no authentication**. It assumes a trusted local user and does not defend against a hostile process already running as that user.

---

<a id="security-model"></a>
## 10 · Security, limits & threat model

<div align="center">
  <img src="docs/diagrams/guardrails.svg" alt="Enforced guardrails: input, runtime, output and storage ceilings" width="100%"/>
</div>

### Threat model

| In scope | Out of scope |
|---|---|
| Untrusted file bytes and metadata in parsers | A hostile process already running as the same host user |
| Malicious media reaching allowlisted decoders | Kernel-level sandbox escapes |
| Command injection via filenames, decoder arguments, or strategy names | Remote multi-user access or authentication |
| Path traversal and workspace escape | Denial of service against the host machine |
| Origin/host confusion against the loopback API | Supply-chain compromise of Python/npm dependencies |
| Unbounded output, time, memory, or file growth | Exfiltration by this application (no upload client or telemetry) |
| Accidental export of local workspace paths | A decoder that reports false data or a user who misreads an observation |
| — | Content safety of metadata or decoder logs |

### Unsandboxed by design

These components run in the backend process, **outside** the decoder sandbox:

- RIFF/WAVE, AIFF/AIFC, FLAC, and MP3/ID3 parsing (Python standard library)
- Mutagen metadata/tag extraction
- Mutation generation
- SQLite storage and report rendering
- `psutil` process sampling on the host

A malicious media file can therefore attempt to exploit the parser or a dependency. The decoder sandbox limits decoder blast radius, not parser blast radius. Use a disposable VM for high-risk material.

### Guardrail table

| Category | Ceiling | Enforcement |
|---|---|---|
| Upload | No application-level cap | Multipart spool + bounded-memory disk copy; disk capacity and parser/runtime resources still apply |
| Variants | `50` per request | Pydantic bound + generator loop |
| Metadata value | `64 KiB` | Mutation validation |
| Parsed chunks | `4,096` | Parser loop guard |
| Metadata text | `4,096` chars | Extraction truncation |
| Mutagen values | `50` per key | Extraction slice |
| Mutagen tag items | `500` | Tag iteration slice |
| Diff log stream | `64 KiB` each | Supervisor buffer |
| Sandbox tmpfs | `16 MiB` | `bwrap --tmpfs` |
| File descriptors | `64` | `RLIMIT_NOFILE` |
| Core dumps | `0` | `RLIMIT_CORE` |
| Execution timeout | `30 s` max | API bound + supervisor clock |
| Sandbox memory | `2,048 MB` max | API bound + `RLIMIT_AS` (Linux) / sampled RSS (macOS) |
| Executions per job | `300` | API precondition |
| Concurrent jobs | `1` | `JobManager` lock |
| Sessions listed | `100` | SQL `LIMIT` |

### Known limitations

- **macOS/ARM64 execution is unverified.** `sandbox-exec` is deprecated; the Seatbelt profile may need adjustment or may be unavailable on a given release. A basic self-test is not a security audit.
- **Parsers are not exhaustive.** MP3 frame-level validation, ID3 extended headers/unsynchronization, FLAC audio-frame verification, full artwork parsing, and every malformed encoding variant are not implemented.
- **Mutagen may fail on damaged files.** Its failure is recorded as a warning; raw parser facts remain authoritative.
- **Metadata mutations are format-specific.** Duplicate/empty/oversized values target RIFF INFO; invalid encodings target ID3 text frames. Unsupported combinations return an error.
- **Triage is bounded.** No full `ddmin`, no debugger stack traces, no exploitability analysis, max 20 edits, and no lossy replay when a preview exceeded 128 bytes. Dropping a length-changing edit can shift later stored offsets, so candidate reconstruction is approximate.
- **Browser-only mode is narrow.** It supports a bounded RIFF/AIFF subset, creates no persisted session, and does not run decoders.
- **One decoder job at a time.** Sampled CPU/RSS values are approximate; short peaks can be missed and are not cgroup quotas.
- **ffprobe acceptance is exit-based.** A zero exit with missing fields is still recorded as accepted, with absent properties showing as `null`.
- **`sndfile-info` is an inspector.** It produces no decoded-output hash and may exit `0` on failure; the adapter inspects text before recording acceptance.
- **Linux assumptions.** `bwrap` must resolve from a fixed directory and `/usr/bin/python3` must exist inside the sandbox.
- **Historical evidence is historical.** `docs/pytest-output.txt` and `docs/ui-e2e-output.json` describe earlier builds, not this checkout.

Report suspected issues privately via the repository's security advisory mechanism. See [`SECURITY.md`](SECURITY.md) for disclosure guidance. Do not publish a working exploit or unrelated private data.

---

<a id="verification"></a>
## 11 · Verification & CI

<div align="center">
  <img src="docs/diagrams/verification.svg" alt="Verification matrix: 73 collected, 63 passed, 10 skipped, and seven CI jobs" width="100%"/>
</div>

### Local run — 2026-12-08

| Property | Value |
|---|---|
| Platform | Linux x86_64 (container) |
| Python | `3.11.2` (project supports `≥3.11`) |
| Node / npm | `22.22.3` / `10.9.8` |
| Sandbox | unavailable (`bubblewrap` not installed) |
| Decoders | unavailable (`ffmpeg`, `sndfile-info` not installed) |

```console
$ python -m pytest -q
63 passed, 10 skipped, 1 warning in 1.45s
```

```console
$ npm run typecheck
> tsc --noEmit
# clean

$ npm run build
vite v7.3.7 building client environment for production...
✓ 2149 modules transformed.
dist/index.html  864.48 kB │ gzip: 482.02 kB
✓ built in 2.70s
```

### Test tiers

| Tier | Collected | Passed | Skipped | Covers |
|---|---:|---:|---:|---|
| `tests/unit` — parsers | 15 | 14 | 1 | Real fixture structure/hash, malformed inputs, FLAC/MP3 metadata (ffmpeg-gated) |
| `tests/unit` — mutation | 24 | 24 | 0 | Determinism, exact offsets, 26 strategies including ten adversarial experiments, dedup, skip reporting, replay inputs, original preservation |
| `tests/unit` — supervisor | 3 | 3 | 0 | Real child execution, exit status, inherited rlimits |
| `tests/unit` — triage | 4 | 4 | 0 | Observed-signal comparison, critical-edit direction, lossy-preview guard, edit cap |
| `tests/integration` — sandbox + adversarial | 8 | 0 | 8 | Decoder output hash, signal vs exit, host home/loopback denial, sndfile zero-exit, adversarial WAV/AIFC/FLAC/MP3 outcomes |
| `tests/end_to_end` — API | 19 | 18 | 1 | Full workflow, >32 MiB streaming upload, range playback, path safety, origin policy, manifests, full strategy-list batch, skip/422 contract, reports, cancel |
| **Total** | **73** | **63** | **10** | |

### The ten skips

| Test | Requires | Why it is skipped here |
|---|---|---|
| `test_generated_flac_and_mp3_metadata` | `ffmpeg` | Encoded fixtures cannot be generated |
| `test_decoder_real_results_and_output_hash` | `bubblewrap` + `ffmpeg` | No sandbox, no decoder |
| `test_supervisor_distinguishes_signal_and_exit_code` | `bubblewrap` | Sandbox unavailable |
| `test_no_host_home_or_host_loopback_access` | `bubblewrap` | Sandbox unavailable |
| `test_sndfile_info_zero_exit_can_still_mean_rejection` | `bubblewrap` + `sndfile-info` | No sandbox; tool also not installed |
| `test_cancel_stops_actual_decoder_worker` | `bubblewrap` + `ffmpeg` | No sandbox, no decoder |
| `test_wav_decoder_facing_mutations_are_deterministic` | `bubblewrap` + `ffmpeg` | New decoder-level experiments are gated |
| `test_flac_metadata_boundary_changes_the_decoded_outcome` | `bubblewrap` + `ffmpeg` | New decoder-level experiments are gated |
| `test_mp3_tag_and_frame_mutations_execute_deterministically` | `bubblewrap` + `ffmpeg` | New decoder-level experiments are gated |
| `test_aifc_compression_confusion_changes_the_decoded_outcome` | `bubblewrap` + `ffmpeg` | New decoder-level experiments are gated |

> **Skips are not passes.** They are environment-gated by design and must be re-run on a machine with the required tools before claiming decoder or isolation verification.

### CI matrix (observed on PR #11, 2026-12-08)

| Job | Runner | What it does | PR #11 result |
|---|---|---|---|
| `python-backend` | ubuntu-latest | Installs bubblewrap + ffmpeg, runs unit/integration/e2e, and fails if adversarial decoder tests skip | Passed |
| `python-backend-macos` | macos-latest | Unit + integration on macOS; decoder tools installed best-effort | Passed |
| `python-backend-no-sandbox` | ubuntu-latest | Asserts execution is disabled without a sandbox | Passed |
| `react-frontend` | ubuntu-latest | `npm ci`, typecheck, production build | Passed |
| `mutation-reproducibility` | ubuntu-latest | Determinism, replay, dedup filters | Passed |
| `parser-malformed-inputs` | ubuntu-latest | Empty/truncated/oversized/garbage inputs | Passed |
| `api-contract` | ubuntu-latest | Health, manifest, dedup, boundary strategies | Passed |

> **What the CI observation does and does not prove.** All seven check runs passed on PR #11, including `python-backend` with `bubblewrap` + `ffmpeg` and a gate that fails if any adversarial decoder test skips. The push run for the merge commit on `main` recorded six passes and one cancelled macOS job, not a test failure. A green macOS job is not a substitute for validating the Seatbelt profile on current Apple Silicon; that path remains unverified here. This local container did not run CI.

### Browser end-to-end (optional, not run here)

With both services running, Chromium installed, and a disposable workspace:

```sh
HEXROT_HOME=/path/to/disposable/workspace node scripts/ui_e2e.mjs
```

The script imports the real fixture, generates five variants, compares bytes, runs available isolated decoders, exports a report, reopens the session, and cancels an active worker. It writes the four screenshots used above (autopsy, mutator, decoder lab, mobile).

### Reproduce the verification

```sh
python scripts/generate_fixtures.py
python -m pytest -q
npx tsc --noEmit
npm run build
python docs/diagrams/generate_diagrams.py   # deterministic SVG regeneration
```

---

<a id="operations"></a>
## 12 · Operations & troubleshooting

### Health checks

```sh
curl -s http://127.0.0.1:8000/api/health | python -m json.tool
curl -s http://127.0.0.1:8000/api/sessions | python -m json.tool
```

`health.isolation.available` must be `true` before decoder execution. `health.decoders[].available` reflects fixed-path executable discovery and version probing.

### Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `503 Decoder execution disabled: …` | Sandbox self-test failed or sandbox absent | Install/repair `bubblewrap`; on macOS verify `sandbox-exec`; read the reason string |
| `422 A selected decoder is unavailable or not allowlisted` | Tool not installed or not in fixed paths | Install into `/usr/bin`, `/usr/local/bin`, `/opt/homebrew/bin`, or `/opt/local/bin` |
| `409 Another decoder job is already running` | Single-job lock | Wait or cancel the active job |
| `409 Job is not running` on cancel | Job already finished | Refresh job status |
| `413 Request exceeds the configured size limit` | Non-upload POST body exceeds 1 MiB | Reduce the JSON request body |
| `400 Empty files are not accepted` | Zero-byte upload | Provide a real file |
| `422 Unknown strategies: [...]` | Strategy name typo or version mismatch | Use the names in `STRATEGIES` / the UI list |
| `503 Fixture missing` on demo | Fixtures not generated | `python scripts/generate_fixtures.py` |
| Backend banner: “Backend unavailable” | API not running, wrong port, or blocked origin | Start uvicorn on `127.0.0.1:8000`; do not use a non-local host |
| Decoder returns `UNKNOWN` | `sndfile-info` output did not include channels/rate | Inspect raw stdout/stderr; ambiguous output is intentionally not “accepted” |
| No decoded-output hash | `ffprobe` / `sndfile-info` do not decode | Use FFmpeg for a decoded-stream SHA-256 |
| UI E2E: Chromium missing | Default `/usr/bin/chromium` absent | `CHROMIUM=/path/to/chromium node scripts/ui_e2e.mjs` |
| UI E2E: no active worker observed | Decoders too fast / not available | Ensure bubblewrap + ffmpeg and repeats > 1 |
| `npm ci` fails | Registry or lockfile mismatch | Use Node `20.19+`/`22.12+`; do not modify the lockfile casually |
| Decoder “REJECTED” looks like a failure | Malformed input was rejected | This is an expected observation, not a tool error |

### Reset a workspace

```sh
# Destructive: removes sessions, variants, and evidence for this HEXROT_HOME only.
rm -rf "${HEXROT_HOME:-$HOME/.hexrot}"
```

Never point `HEXROT_HOME` at a directory containing unrelated files.

### Performance notes

| Operation | Typical behavior |
|---|---|
| Parse a 4 KiB fixture | Milliseconds |
| Generate 5 variants | Milliseconds |
| Poll a decoder job | Every `700 ms` from the UI |
| Health polling | Every `15 s` while connected |
| API request timeout | `8 s` default (uploads have no client timeout; triage `120 s`) |
| Typical decoder run | Hundreds of milliseconds; bounded by timeout |

### Adding a decoder or strategy

- **Decoder:** follow [`docs/adapters.md`](docs/adapters.md). Add a fixed ID, fixed executable, version probe, argv builder, bounded interpreter, and real-fixture tests. Update the compatibility matrix.
- **Strategy:** add to `STRATEGIES`, keep it reproducible from `(original, seed, strategy, index, region, limits)`, record exact offsets/hashes, and test applicability failures. Update the strategy matrix and [`CONTRIBUTING.md`](CONTRIBUTING.md) if the contract changes.

---

<a id="repository-map"></a>
## 13 · Repository map

```text
HEXROT.EXE/
├── backend/
│   ├── main.py                 # FastAPI app, 16 routes, guards, triage orchestration
│   ├── config.py               # MAX_MUTATIONS, MAX_METADATA_VALUE, MAX_LOG, HEXROT_HOME
│   ├── parsers/audio.py        # Bounded RIFF/WAVE, AIFF/AIFC, FLAC, MP3/ID3 parsers
│   ├── metadata/inspection.py  # Raw text extraction, Mutagen supplementation, labeled heuristics
│   ├── mutation/engine.py      # Editor, 26 strategies, batch report/dedup, replay manifest
│   ├── storage/database.py     # SQLite WAL index + UUID workspace
│   ├── decoders/adapters.py    # Fixed allowlist, argv builders, output interpreters, acceptance
│   ├── workers/isolation.py    # bubblewrap / sandbox-exec commands + self-test
│   ├── workers/supervisor.py   # In-sandbox rlimits + true wait status + bounded logs
│   ├── workers/runner.py       # Host-side process control, sampling, result schema
│   ├── workers/jobs.py         # Single active job, progress, cancel, restart recovery
│   ├── analysis/differential.py# Observed-only comparison and findings
│   └── reports/export.py       # Canonical JSON bundle + Markdown/HTML rendering
├── src/
│   ├── App.tsx                 # Seven-module shell + status bar
│   ├── components/             # Chrome, HexViewer, AudioPlayback, Console, Palette
│   ├── hooks/useWorkspace.ts   # Backend/browser mode, polling, actions
│   ├── pages/                  # Autopsy, Metadata, Mutator, DecoderLab,
│   │                           # Differential, CrashVault, Evidence
│   ├── services/api.ts         # Loopback API client + formatting helpers
│   ├── services/browserAnalysis.ts # Deliberately small in-browser parser
│   ├── types/index.ts          # Shared frontend types
│   └── index.css               # Green-phosphor terminal system + reduced-motion rules
├── tests/
│   ├── unit/                   # Parsers, mutation, supervisor, triage
│   ├── integration/            # Sandbox + adversarial decoder experiments
│   ├── end_to_end/             # API workflow and contracts
│   └── fixtures/               # Seven deterministic synthetic audio files
├── scripts/
│   ├── generate_fixtures.py    # Deterministic 8 kHz mono PCM fixtures
│   ├── run-local.sh            # API + Vite launcher, loopback only
│   └── ui_e2e.mjs              # Playwright browser workflow + screenshots
├── docs/
│   ├── diagrams/               # SVG sources + deterministic generator
│   ├── screenshots/            # UI captures (regenerated by scripts/ui_e2e.mjs)
│   ├── architecture.md         # Layer/isolation/API narrative
│   ├── adapters.md             # Decoder adapter contract
│   ├── fixtures.md             # Fixture expectations
│   ├── audit-0.2.0.md          # Engineering audit
│   ├── verification-0.1.1.md   # Historical verification
│   └── roadmap.md              # Roadmap and non-goals
├── public/fixtures/reference.wav # Browser-only demo fixture
├── .github/workflows/verify.yml  # Seven-job CI matrix
├── .github/workflows/pages.yml   # GitHub Pages browser preview
├── vite.config.ts              # Relative-base single-file production build
├── pyproject.toml              # Python package + pytest configuration
├── package.json                # React/Vite/Tailwind frontend
└── SECURITY.md, CONTRIBUTING.md, LICENSE
```

### Where to change what

| Goal | Files |
|---|---|
| Add a mutation strategy | `backend/mutation/engine.py`, `tests/unit/test_mutation.py`, README strategy table |
| Add a decoder | `backend/decoders/adapters.py`, `backend/workers/isolation.py`, `tests/integration/test_sandbox.py` |
| Change API limits | `backend/config.py`, `backend/main.py` Pydantic models, tests, README guardrails |
| Change the UI | `src/pages/*`, `src/components/*`, `src/index.css` |
| Change evidence schema | `backend/reports/export.py`, `tests/end_to_end/test_workflow.py` |
| Regenerate diagrams | `docs/diagrams/generate_diagrams.py` |
| Change CI | `.github/workflows/verify.yml` |

---

<a id="roadmap"></a>
## 14 · Roadmap

### Shipped in 0.2.0

- Six boundary-value mutation strategies and format-aware chunk-level testing.
- Ten decoder-facing experiments across WAV/AIFC/FLAC/MP3, with gated integration coverage.
- SHA-256 deduplication during batch generation.
- Structured reproduction manifests for every variant.
- Bounded single-edit-drop triage (corrected in this revision to use the observed signal and refuse lossy replay).
- Tighter macOS Seatbelt profile: no global `process-fork`, writes limited to `/dev/null`, explicit executable/input/supervisor allowlist.
- 12 malformed-input parser tests and a seven-job CI matrix.
- Unlimited local uploads with disk spooling, plus byte-range playback and a playback-clock-to-byte hex playhead.
- Green-phosphor terminal UI with a command palette, console drawer, and reduced-motion-safe effects.

### Next

| Priority | Work | Why |
|---|---|---|
| P0 | Validate the macOS profile on Apple Silicon; record a current run | The profile is unverified and `sandbox-exec` is deprecated |
| P1 | Add Playwright E2E to CI with dependency checks | Browser workflow is only script-verified |
| P1 | Retain decoder CI reports as downloadable artifacts | CI runs the Linux sandbox suite, but only logs are retained |
| P1 | Implement true bounded `ddmin` over edit subsets | Current triage is single-edit-drop only |
| P2 | Deeper MP3 frame and FLAC frame inspection | Parser coverage is structure-level |
| P2 | cgroup/container resource enforcement | Sampled RSS/CPU is approximate |
| P2 | Additional sandboxed decoders (SoX, reference FLAC, mpg123) | Improve independent comparison |
| P3 | HTML report formatting beyond escaped Markdown | Current HTML is a safe readable snapshot |

### Explicit non-goals

- Cloud upload, remote analysis, or telemetry.
- Exploit payload generation, automatic exploitation, or weaponization.
- Multi-user authentication or public binding of the loopback API.
- Migrating the local SQLite workflow to PostgreSQL.
- Claiming a CVE or exploitability from an observation.

---

<a id="changelog"></a>
## 15 · Changelog

### README and verification refresh — 2026-12-08

- Re-audited the documented counts against source: 26 strategies, 16 API routes, 3 decoder adapters, 7 CI jobs, 73 collected / 63 passed / 10 skipped.
- Corrected the verification environment record (Python 3.11.2, Node 22.22.3), the stale `continue-on-error` description of the macOS CI job, and the claim that CI had never been observed. All seven PR #11 checks passed.
- Replaced the former 32 MiB values in the replay example with `null`, matching the optional mutation output ceiling.
- Updated the architecture diagram to 26 strategies, the hero and verification date stamps, and the CI status shown in the verification chart.
- Regenerated all four screenshots from the current build and documented the safe disabled decoder path used for the capture.
- Expanded the repository map and roadmap to cover the terminal interaction layer, uncapped uploads, playback, adversarial experiments, and the observed CI result.

### Adversarial decoder experiments and batch honesty — 2026-12-08

- Added ten decoder-facing mutation experiments: `fmt_codec_confusion`, `fmt_block_align_zero`, `fmt_short_declared`, `channel_count_zero`, `id3_frame_overflow`, `id3_unsync_flag`, `flac_streaminfo_extreme`, `flac_last_block_clear`, `aifc_compression_confusion`, and `mp3_frame_header_scrub`.
- **Fixed a crash:** a batch containing only inapplicable strategies raised `UnboundLocalError` and returned HTTP `500`. It now returns `422` with the strategy and reason, and partial batches expose every skipped attempt in `manifest.skipped`.
- **Fixed a strategy crash:** `boundary_min` on FLAC could raise `IndexError` when every metadata block had zero actual size.
- **Performance:** decoder version probes are cached for 30 s, so health polling and each decoder execution no longer spawn `ffmpeg -version` / `sndfile-info --version` repeatedly.
- **Performance:** SQLite connections are now closed deterministically, and `list_jobs` uses one query instead of one query per job.
- **Guardrail fix:** Mutagen tag iteration now stops at 500 without materializing the full tag list, matching the documented cap.
- Updates the mutation UI with the new strategy labels and skip manifest, plus the README and verification diagrams.
- Added gated decoder-level integration tests for all ten adversarial experiments across WAV, AIFC, FLAC, and MP3, including repeat-run reproducibility and the FLAC cleared-metadata-boundary case. The AIFC fixture uses a 22-byte `COMM` compression field; rewriting `NONE` to `sowt` changes the decoded PCM hash.
- The mutation request cap now derives from `len(STRATEGIES)` instead of a separate constant.
- Verified: **73 collected / 63 passed / 10 skipped**; `tsc --noEmit` clean; production bundle `864.48 kB` (`482.02 kB` gzip). The PR #11 check suite passed all seven jobs, including the no-skip adversarial decoder gate.
- Manual smoke test only (unsandboxed, synthetic inputs, FFmpeg `9.0.2`, not the app's gated execution path): `fmt_codec_confusion`, `fmt_short_declared`, and `channel_count_zero` were rejected with decoder-specific errors on WAV; `flac_last_block_clear` exited `0` but produced an **empty decoded-stream hash**, a silent-truncation observation. `flac_streaminfo_extreme` was rejected by the FLAC decoder. No signal termination was observed, and none of this establishes exploitability. An earlier constructed AIFC fixture had no decodable audio; a second AIFC built from the AIFF fixture with a 22-byte `COMM` field decoded, and rewriting `NONE` to `sowt` changed the decoded PCM hash unsandboxed.

### Unlimited local uploads and synchronized playback — 2026-11-22

- Removed the 32 MiB upload ceiling; multipart uploads spool to disk, the backend copies them in bounded-memory chunks, and analysis uses read-only mappings.
- Added a real-time audio player and signal envelope with seeking, playback-clock-to-byte mapping, live hex playhead highlighting, and byte-range media streaming.
- Made mutation output ceilings optional instead of inheriting the former 32 MiB cap; retained an optional user-configurable limit.
- Updated the API, security guidance, and diagrams; added regression coverage for uploads above 32 MiB, range playback, and local-origin CORS.
- Verified: **58 collected / 52 passed / 6 skipped**; frontend typecheck and production build pass.

### Documentation revision — 2026-11-19

- Rebuilt this README with color-coded sections, a diagram suite, charts, an API reference, guardrail tables, and an explicit evidence-claim ladder.
- Added `docs/diagrams/generate_diagrams.py` and six deterministic SVGs (hero, architecture, workflow, trust boundary, verification, guardrails).
- **Fixed triage correctness:** single-edit-drop analysis now compares candidates against the **observed run signal** instead of a missing mutation field that made every edit appear critical.
- Added a lossy-replay guard: triage refuses to rebuild candidates when any edit preview was truncated at 128 bytes.
- Added four regression tests (`tests/unit/test_triage.py`); at that revision the suite was **56 collected / 50 passed / 6 skipped**.
- Corrected the AIFF `negative_duration` edit to zero `numSampleFrames` at the true COMM body offset (`+2`, after channels), with fixture coverage.
- Corrected the frontend header version label from `v0.1.1` to `v0.2.0`.

### 0.2.0

- Added six boundary-value strategies: `boundary_min`, `boundary_max`, `boundary_off_by_one`, `zero_length_field`, `max_syncsafe`, `negative_duration`.
- Added SHA-256 deduplication to batch mutation generation.
- Every mutation records a structured `reproduction_inputs` manifest.
- Added bounded delta debugging to crash triage.
- Tightened the macOS `sandbox-exec` profile; added 12 malformed-input parser tests.
- Expanded CI to seven jobs and bumped API/frontend to 0.2.0.

### 0.1.1

- Moved decoder resource limits into the sandbox supervisor, avoiding `preexec_fn` in worker threads.
- Added regression tests for real child execution, exit status, and inherited limits.
- Added the one-command local launcher and deterministic fixtures.
- Strengthened `.gitignore`, naming, documentation links, and lockfile metadata.
- Removed the bundled virtual environment and build caches from the upload archive.

### Version matrix

| Component | Version |
|---|---|
| Python package / API | `0.2.0` |
| npm package / UI | `0.2.0` |
| Evidence schema | `hexrot-evidence-v1` |
| Mutation engine | 26 strategies |
| Decoder adapters | 3 |

---

<a id="glossary"></a>
## 16 · Glossary & references

| Term | Meaning here |
|---|---|
| **Autopsy** | Static inspection of container structure, chunks, metadata, and warnings |
| **Variant / mutation** | A new file produced by seeded edits to a copy of the original |
| **Edit ledger** | Ordered offsets, lengths, previews, and byte hashes for each change |
| **Deduplication** | Skipping a variant whose SHA-256 matches the original or an earlier variant |
| **Acceptance** | The decoder's process-level outcome, interpreted per adapter (not “file is valid”) |
| **Differential** | A comparison of observed outcomes across files, decoders, or repeats |
| **Signal termination** | The process was killed by a signal; true value comes from `waitpid` inside the sandbox |
| **Reproducible crash** | The same signal observed in both triage reruns with the same input/limits |
| **Resource anomaly** | Timeout, limit flag, or sampled usage near the configured ceiling |
| **Single-edit-drop** | Triage method that removes one edit at a time to find contributing candidates |
| **Evidence bundle** | Canonical JSON plus rendered Markdown/HTML for a session |
| **Isolation self-test** | A harmless probe that must pass before any decoder job starts |
| **Heuristic** | A labeled interpretation (URL, path, encoding, duplicate tag), not a security finding |

### References

- [Mutagen documentation](https://mutagen.readthedocs.io/en/latest/)
- [bubblewrap manual](https://manpages.debian.org/unstable/bubblewrap/bwrap.1.en.html)
- [Homebrew libsndfile](https://formulae.brew.sh/formula/libsndfile)
- Local `man sandbox-exec` on macOS (deprecated by Apple)
- [Vite 7](https://vite.dev/) · [React 19](https://react.dev/) · [FastAPI](https://fastapi.tiangolo.com/)

### Project documents

- [`SECURITY.md`](SECURITY.md) — threat model, isolation caveats, disclosure
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — reproducibility and review rules
- [`docs/architecture.md`](docs/architecture.md) — layer and isolation narrative
- [`docs/adapters.md`](docs/adapters.md) — decoder adapter contract
- [`docs/fixtures.md`](docs/fixtures.md) — fixture expectations and hashes
- [`docs/roadmap.md`](docs/roadmap.md) — priorities and non-goals
- [`docs/diagrams/README.md`](docs/diagrams/README.md) — diagram palette and regeneration

---

<a id="license"></a>
## License

MIT — see [`LICENSE`](LICENSE).

<div align="center">
  <sub><strong>CHURCH OF MALWARE</strong> · AUDIO RESEARCH DIVISION<br/>
  Authorized research only. Corrupt the format. Expose the fault.</sub>
</div>
