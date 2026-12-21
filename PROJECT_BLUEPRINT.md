# TITANRAGE / AI CYBERDECK OS — MASTER TECHNICAL BLUEPRINT
> **Auto-Generated Exhaustive System Manifest** | **Updated:** 2026-12-21 14:10:23 UTC | **Branch:** main (a640f3a)

## 1. Interactive AST Dependency Graph

```mermaid
graph TD
    batch_swarm --> auto_sync
    batch_swarm --> cyberdeck_os
    batch_swarm --> phase2_fusion
    batch_swarm --> self_trainer
    cyberdeck_ui --> ast_memory
    cyberdeck_ui --> auto_sync
    cyberdeck_ui --> phase2_fusion
    cyberdeck_ui --> self_trainer
    export_godot4_project --> auto_sync
    export_godot4_project --> cloud_brain
    export_godot4_project --> phase2_fusion
    feedback_swarm --> ast_memory
    feedback_swarm --> auto_sync
    feedback_swarm --> phase2_fusion
    feedback_swarm --> self_trainer
    ncm_proposer --> phase2_fusion
    ncm_tasks_v3 --> ncm_tasks_v2
    rage_4lang_architect --> ast_memory
    rage_4lang_architect --> auto_sync
    rage_4lang_architect --> phase2_fusion
    rage_4lang_architect --> self_trainer
    run_14b_architect --> ast_memory
    run_14b_architect --> auto_sync
    run_14b_architect --> phase2_fusion
    run_14b_architect --> self_trainer
    run_32b_upgrade --> ast_memory
    run_32b_upgrade --> auto_sync
    run_32b_upgrade --> phase2_fusion
    run_32b_upgrade --> self_trainer
    run_32b_upgrade --> tiered_brain
    self_trainer --> ast_memory
    self_trainer --> phase2_fusion
    smart_router --> cloud_brain
    titan_rage_studio --> phase2_fusion
    upgrade_titan_rage_studio --> auto_sync
```

## 2. Live Repository Telemetry
- **Working Dir:** /home/runner/work/Nemotron-NCM/Nemotron-NCM | **HF Cache:** /tmp/hf_cache
- **Tracked Files:** 122 (.py: 28, .rs: 21, .lock: 10, .toml: 10, .wgsl: 8, .json: 7, .vdf: 6, .jsonl: 5, .yml: 4, .md: 3, .gd: 3, .safetensors: 2, .jinja: 2, .cpp: 2, .lua: 2, none: 1, .pem: 1, .txt: 1, .cfg: 1, .tscn: 1, .godot: 1, .db: 1, .gdextension: 1) | **Total LOC:** 5,770 (103202.5 KB)

## 3. LoRA Adapter & Verified Dataset Status
- **LoRA Adapter:** `titan_engine_lora/` | Base: `Qwen/Qwen2.5-Coder-7B-Instruct` | r=16, alpha=32
- **Verified Dataset:** `cyberdeck_verified_dataset.jsonl` (**32** verified builds, 198.0 KB)

## 4. Complete File Tree
```text
├── **.github/**
│   └── **workflows/**
│       ├── `ai_healer.yml` (1.5 KB)
│       ├── `build_web.yml` (2.1 KB)
│       ├── `steam_release.yml` (1.0 KB)
│       └── `update_blueprint.yml` (1.5 KB)
├── **.gradio/**
│   └── `certificate.pem` (1.9 KB)
├── **adapters/**
│   └── **titan_engine_lora_v4/**
│       ├── `adapter_config.json` (1.3 KB)
│       ├── `adapter_model.safetensors` (39453.3 KB)
│       ├── `chat_template.jinja` (2.4 KB)
│       ├── `lora_v4.txt` (37.7 KB)
│       ├── `README.md` (5.1 KB)
│       ├── `tokenizer.json` (11154.4 KB)
│       └── `tokenizer_config.json` (4.8 KB)
├── **CyberArenaEngine/**
│   ├── **shaders/**
│   │   └── `main.wgsl` (0.3 KB)
│   ├── **src/**
│   │   ├── `arena_map.rs` (0.2 KB)
│   │   └── `main.rs` (1.2 KB)
│   ├── `Cargo.lock` (0.2 KB)
│   ├── `Cargo.toml` (0.1 KB)
│   └── `steam_build.vdf` (0.1 KB)
├── **Titan14BPhysicsCore/**
│   ├── **src/**
│   │   ├── `arena_map.rs` (0.3 KB)
│   │   └── `main.rs` (2.0 KB)
│   ├── `Cargo.lock` (0.2 KB)
│   └── `Cargo.toml` (0.1 KB)
├── **Titan32BPhysicsCore/**
│   ├── **src/**
│   │   ├── `arena_map.rs` (0.3 KB)
│   │   ├── `lib.rs` (1.1 KB)
│   │   └── `main.rs` (4.0 KB)
│   ├── `Cargo.lock` (0.2 KB)
│   ├── `Cargo.toml` (0.2 KB)
│   └── `TitanPhysics.gdextension` (0.3 KB)
├── **titan_engine_lora/**
│   ├── `adapter_config.json` (1.1 KB)
│   ├── `adapter_model.safetensors` (39453.3 KB)
│   ├── `chat_template.jinja` (2.4 KB)
│   ├── `README.md` (5.1 KB)
│   ├── `tokenizer.json` (11154.5 KB)
│   └── `tokenizer_config.json` (4.8 KB)
├── **TitanBidirectionalArena/**
│   ├── **src/**
│   │   ├── `arena_map.rs` (0.3 KB)
│   │   └── `main.rs` (1.7 KB)
│   ├── `Cargo.lock` (0.2 KB)
│   └── `Cargo.toml` (0.1 KB)
├── **TitanCombatCore/**
│   ├── **shaders/**
│   │   └── `main.wgsl` (0.3 KB)
│   ├── **src/**
│   │   ├── `arena_map.rs` (0.2 KB)
│   │   └── `main.rs` (1.8 KB)
│   ├── `Cargo.lock` (0.2 KB)
│   ├── `Cargo.toml` (0.1 KB)
│   └── `steam_build.vdf` (0.1 KB)
├── **TitanEnemyAI/**
│   ├── **shaders/**
│   │   └── `main.wgsl` (0.3 KB)
│   ├── **src/**
│   │   ├── `arena_map.rs` (0.2 KB)
│   │   └── `main.rs` (2.0 KB)
│   ├── `Cargo.lock` (0.2 KB)
│   ├── `Cargo.toml` (0.1 KB)
│   └── `steam_build.vdf` (0.1 KB)
├── **TitanGrapplePhysics/**
│   ├── **shaders/**
│   │   └── `main.wgsl` (0.3 KB)
│   ├── **src/**
│   │   ├── `arena_map.rs` (0.2 KB)
│   │   └── `main.rs` (2.1 KB)
│   ├── `Cargo.lock` (0.2 KB)
│   ├── `Cargo.toml` (0.1 KB)
│   └── `steam_build.vdf` (0.1 KB)
├── **TitanLootEconomy/**
│   ├── **shaders/**
│   │   └── `main.wgsl` (0.3 KB)
│   ├── **src/**
│   │   ├── `arena_map.rs` (0.2 KB)
│   │   └── `main.rs` (1.0 KB)
│   ├── `Cargo.lock` (0.2 KB)
│   ├── `Cargo.toml` (0.1 KB)
│   └── `steam_build.vdf` (0.1 KB)
├── **TitanMultiplayerSync/**
│   ├── **shaders/**
│   │   └── `main.wgsl` (0.3 KB)
│   ├── **src/**
│   │   ├── `arena_map.rs` (0.2 KB)
│   │   └── `main.rs` (1.6 KB)
│   ├── `Cargo.lock` (0.2 KB)
│   ├── `Cargo.toml` (0.1 KB)
│   └── `steam_build.vdf` (0.1 KB)
├── **TitanRAGE_Engine/**
│   ├── **animations/**
│   │   └── `tactical_sprint.anim.json` (4.4 KB)
│   ├── **physics/**
│   │   ├── `active_ragdoll.cpp` (1.9 KB)
│   │   └── `motion_matching.cpp` (2.1 KB)
│   ├── **scripts/**
│   │   ├── `crowd_traffic.lua` (0.6 KB)
│   │   └── `mission_director.lua` (3.5 KB)
│   ├── **shaders/**
│   │   ├── `rage_atmosphere.wgsl` (0.8 KB)
│   │   └── `volumetric_pbr.wgsl` (1.5 KB)
│   ├── **src/**
│   │   ├── `arena_map.rs` (0.5 KB)
│   │   └── `main.rs` (0.9 KB)
│   ├── `Cargo.lock` (0.2 KB)
│   └── `Cargo.toml` (0.1 KB)
├── **TitanRAGE_Godot4/**
│   └── **scripts/**
│       ├── `heli_ai.gd` (0.8 KB)
│       └── `player.gd` (2.2 KB)
├── `.gitignore` (0.1 KB)
├── `ai_jury.py` (5.7 KB)
├── `ast_memory.py` (2.0 KB)
├── `auto_sync.py` (3.7 KB)
├── `batch_swarm.py` (2.1 KB)
├── `blueprint_scribe.py` (8.4 KB)
├── `cloud_brain.py` (3.6 KB)
├── `cyberdeck_os.py` (7.8 KB)
├── `cyberdeck_ui.py` (4.6 KB)
├── `cyberdeck_verified_dataset.jsonl` (198.0 KB)
├── `distill.py` (5.9 KB)
├── `export_godot4_project.py` (5.2 KB)
├── `export_presets.cfg` (0.7 KB)
├── `feedback_swarm.py` (4.2 KB)
├── `main.tscn` (0.2 KB)
├── `ncm_coprocessor.py` (0.8 KB)
├── `ncm_proposer.py` (8.3 KB)
├── `ncm_tasks_v2.py` (3.8 KB)
├── `ncm_tasks_v3.py` (9.4 KB)
├── `ncm_tasks_v4.py` (2.1 KB)
├── `ncm_verified.jsonl` (365.8 KB)
├── `ncm_verified_v3.jsonl` (819.0 KB)
├── `ncm_verified_v4.jsonl` (296.7 KB)
├── `phase2_fusion.py` (2.6 KB)
├── `PhysicsTest.gd` (0.7 KB)
├── `project.godot` (0.3 KB)
├── `PROJECT_BLUEPRINT.md` (38.3 KB)
├── `rage_4lang_architect.py` (6.4 KB)
├── `run_14b_architect.py` (3.2 KB)
├── `run_32b_upgrade.py` (2.6 KB)
├── `self_trainer.py` (1.9 KB)
├── `SESSION_STATE.md` (0.3 KB)
├── `smart_router.py` (2.8 KB)
├── `state.db` (1.9 KB)
├── `tiered_brain.py` (3.0 KB)
├── `titan_rage_studio.py` (7.1 KB)
├── `titanrage_distilled_dataset.jsonl` (62.8 KB)
├── `train_lora.py` (3.0 KB)
├── `upgrade_pipeline_v2.py` (4.4 KB)
├── `upgrade_titan_rage_studio.py` (6.0 KB)
└── `upgrade_v1_1.py` (1.6 KB)
```

## 5. Recent Git Commits
- a640f3a (2026-12-21) — Add v4 LoRA adapter (132/132 eval)
- b322bb7 (2026-12-21) — 📄 Auto-Update: Project Blueprint regenerated via CI
- c4823c1 (2026-12-21) — Add assignment_variant task family and v4 data
- 0ee32eb (2026-12-13) — 📄 Auto-Update: Project Blueprint regenerated via CI
- 8b61c49 (2026-12-13) — Add v3 tasks and verified data
- 8149849 (2026-12-13) — 📄 Auto-Update: Project Blueprint regenerated via CI
- 4301967 (2026-12-13) — Add NCM-grounded task templates v3
- af5411f (2026-12-13) — 📄 Auto-Update: Project Blueprint regenerated via CI
- 433454a (2026-12-13) — Enhance API handling and implement parallel execution
- 9a05b14 (2026-12-12) — 📄 Auto-Update: Project Blueprint regenerated via CI
- e96f0cd (2026-12-12) — Add NCM verified dataset and proposer
- 7a560c9 (2026-12-11) — 📄 Auto-Update: Project Blueprint regenerated via CI

## 6. Exhaustive Module & Symbol-Level Inventory

### `.github/workflows/ai_healer.yml`
- **Binary/Large Asset:** 1,587 bytes | **SHA-256:** 6d0e0b669a5f

### `.github/workflows/build_web.yml`
- **Binary/Large Asset:** 2,107 bytes | **SHA-256:** 584706b3598c

### `.github/workflows/steam_release.yml`
- **Binary/Large Asset:** 989 bytes | **SHA-256:** 0e64e8195e63

### `.github/workflows/update_blueprint.yml`
- **Binary/Large Asset:** 1,520 bytes | **SHA-256:** e3cccfd6a2fd

### `.gitignore`
- **Binary/Large Asset:** 87 bytes | **SHA-256:** 4ba9a60c25fe

### `.gradio/certificate.pem`
- **Binary/Large Asset:** 1,939 bytes | **SHA-256:** 22b557a27055

### `adapters/titan_engine_lora_v4/adapter_config.json`
- **Size:** 1,282 bytes | **Lines:** 52 | **SHA-256:** c192640aba99

### `adapters/titan_engine_lora_v4/adapter_model.safetensors`
- **Binary/Large Asset:** 40,400,200 bytes | **SHA-256:** 863a46037560

### `adapters/titan_engine_lora_v4/chat_template.jinja`
- **Binary/Large Asset:** 2,507 bytes | **SHA-256:** cd8e9439f057

### `adapters/titan_engine_lora_v4/lora_v4.txt`
- **Binary/Large Asset:** 38,620 bytes | **SHA-256:** bdb23d62c704

### `adapters/titan_engine_lora_v4/README.md`
- **Size:** 5,260 bytes | **Lines:** 210 | **SHA-256:** f1c27e104dbd

### `adapters/titan_engine_lora_v4/tokenizer.json`
- **Binary/Large Asset:** 11,422,082 bytes | **SHA-256:** ea43b2885426

### `adapters/titan_engine_lora_v4/tokenizer_config.json`
- **Size:** 4,907 bytes | **Lines:** 217 | **SHA-256:** fdb4e341adfd

### `ai_jury.py`
- **Size:** 5,846 bytes | **Lines:** 174 | **SHA-256:** ad1e6db3ba9e
- **Imports:** json, os, re, requests, shutil, subprocess, sys
- **Constants:** GH_TOKEN, ANTHROPIC_API_KEY, ANTHROPIC_URL, GITHUB_MODELS_URL, MEMORY_FILE
- **Function `def load_memory()`**
- **Function `def save_memory(memory, new_entry)`**
- **Function `def ask_github_model(model_id, system_prompt, user_prompt)`**
- **Function `def ask_claude(system_prompt, user_prompt)`**
- **Function `def extract_code_block(text)`**
- **Function `def test_code(directory)`**
- **Function `def run_battle(filepath)`**

### `ast_memory.py`
- **Size:** 2,063 bytes | **Lines:** 51 | **SHA-256:** c6a437c1ca2b
- **Imports:** os, tree_sitter, tree_sitter_rust
- **Constants:** RUST_LANG
- **Class `ASTCodebaseGraph`**: ['Phase 3 Upgrade: Parses multi-file engine codebases into an Abstract Syntax Tree (AST)', 'symbol index so Cyberdeck sub-agents see exact structs, functions, and constants.']
  - `def __init__(self, project_root)`
  - `def _extract_rust_symbols(self, filepath) -> list[str]`
  - `def build_context_map(self) -> str`

### `auto_sync.py`
- **Size:** 3,838 bytes | **Lines:** 80 | **SHA-256:** 15a430ca6a63
- **Imports:** datetime, json, os, shutil, subprocess
- **Constants:** DRIVE_DIR, STAGE_DIR
- **Function `def _run(cmd, cwd, check)`**
- **Function `def setup_auto_git(github_user, repo_name, github_token, email)`**
- **Function `def write_session_state(work_dir, blox_repo, ncm_repo)`**
- **Function `def sync_now(commit_msg)`**

### `batch_swarm.py`
- **Size:** 2,153 bytes | **Lines:** 43 | **SHA-256:** 38c6320c0ce5
- **Imports:** auto_sync, cyberdeck_os, os, phase2_fusion, self_trainer
- **Constants:** MISSIONS
- **Function `def run_batch_factory()`**

### `blueprint_scribe.py`
- **Size:** 8,597 bytes | **Lines:** 161 | **SHA-256:** 4bf428251010
- **Imports:** ast, datetime, hashlib, json, pathlib, re, subprocess
- **Constants:** ROOT_DIR, OUTPUT_FILE, IGNORE_DIRS, BT, NL
- **Function `def _run_git(args)`**
- **Function `def _sha256(path)`**
- **Function `def _py_symbols(source)`**
- **Function `def _polyglot_symbols(source, ext)`**
- **Function `def _dir_tree(base, prefix)`**
- **Function `def _lora_and_ds()`**
- **Function `def generate_project_blueprint()`**

### `cloud_brain.py`
- **Size:** 3,637 bytes | **Lines:** 92 | **SHA-256:** 6e816c70ac4a
- **Imports:** kaggle_secrets, os, requests
- **Function `def _get_secret(name) -> str`**
- **Function `def _clean_code(msg) -> str`**
- **Function `def ask_free_cloud_coder(system_prompt, user_prompt, model) -> str`**

### `CyberArenaEngine/Cargo.lock`
- **Binary/Large Asset:** 160 bytes | **SHA-256:** d71a8f534f48

### `CyberArenaEngine/Cargo.toml`
- **Size:** 87 bytes | **Lines:** 6 | **SHA-256:** 5c2723e5ef20

### `CyberArenaEngine/shaders/main.wgsl`
- **Size:** 318 bytes | **Lines:** 8 | **SHA-256:** d188a85911db
- **Symbols & Entrypoints:**
  - `struct Camera { view_proj: mat4x4<f32> };`
  - `@vertex fn vs_main(@location(0) pos: vec3<f32>) -> @builtin(position) vec4<f32> {`
  - `@fragment fn fs_main() -> @location(0) vec4<f32> {`

### `CyberArenaEngine/src/arena_map.rs`
- **Size:** 238 bytes | **Lines:** 4 | **SHA-256:** c773ac11a271
- **Symbols & Entrypoints:**
  - `pub const ARENA_SPAWNS: [(usize, usize); 3] = [(0, 0), (1, 7), (2, 3)];`
  - `pub const ARENA_OBJECTIVES: [(usize, usize); 3] = [(0, 2), (1, 8), (2, 4)];`
  - `pub const COVER_PILLAR_COUNT: usize = 6;`

### `CyberArenaEngine/src/main.rs`
- **Size:** 1,217 bytes | **Lines:** 57 | **SHA-256:** d3120492e7da
- **Symbols & Entrypoints:**
  - `const ARENA_SPAWNS: [(usize, usize); 10] = [`
  - `const PHYSICS_DT: f32 = 1.0 / 60.0;`
  - `struct Entity {`
  - `struct World {`
  - `impl World {`
  - `fn new() -> Self {`
  - `fn spawn_entities(&mut self) {`
  - `fn update_physics(&mut self) {`
  - `fn log_achievement(achievement_name: &str) {`
  - `fn main() {`

### `CyberArenaEngine/steam_build.vdf`
- **Binary/Large Asset:** 136 bytes | **SHA-256:** eb015d2ce528

### `cyberdeck_os.py`
- **Size:** 8,005 bytes | **Lines:** 158 | **SHA-256:** 0ce07c933483
- **Imports:** dataclasses, gc, os, rich.console, rich.panel, rich.syntax, rich.table, subprocess, tempfile, time, torch, transformers, typing
- **Constants:** CARTRIDGES
- **Class `EngineCartridge`**
- **Class `CyberdeckOS`**
  - `def __init__(self, cartridge_key, model_id)`
  - `def swap_cartridge(self, cartridge_key)`
  - `def boot_hud(self, project_name)`
  - `def _run_llm(self, role, prompt, max_tokens) -> str`
  - `def build_titan_steam_game(self, project_name, mission)`

### `cyberdeck_ui.py`
- **Size:** 4,707 bytes | **Lines:** 95 | **SHA-256:** 7919cd33d7e6
- **Imports:** ast_memory, auto_sync, gradio, os, phase2_fusion, self_trainer
- **Function `def preview_ncm_and_ast(seed_idx)`**
- **Function `def run_cyberdeck_mission(project_name, cartridge, mission_brief, seed_idx, auto_github)`**

### `cyberdeck_verified_dataset.jsonl`
- **Size:** 202,764 bytes | **Lines:** 32 | **SHA-256:** c375b9c8f718

### `distill.py`
- **Size:** 6,036 bytes | **Lines:** 134 | **SHA-256:** 8512820616f6
- **Imports:** json, os, random, re, requests, shutil, subprocess, time
- **Constants:** NVIDIA_API_KEY, DATASET_FILE
- **Function `def ask_nemotron(prompt, language)`**
- **Function `def extract_code(text)`**
- **Function `def test_code(code, ext)`**: ["Tests code in an isolated sandbox so we don't break the main engine."]

### `export_godot4_project.py`
- **Size:** 5,296 bytes | **Lines:** 107 | **SHA-256:** c32f8576644e
- **Imports:** auto_sync, cloud_brain, kaggle_secrets, os, phase2_fusion, subprocess, sys, zipfile
- **Constants:** PROJ

### `export_presets.cfg`
- **Binary/Large Asset:** 741 bytes | **SHA-256:** 869cb2ff31d5

### `feedback_swarm.py`
- **Size:** 4,263 bytes | **Lines:** 79 | **SHA-256:** d6dcf693a8e9
- **Imports:** ast_memory, auto_sync, os, phase2_fusion, self_trainer, subprocess
- **Class `BidirectionalDualHemisphere`**: ['True Dual-Hemisphere Swarm:', '- Right Hemisphere (NCM): Solves global spatial constraints & arena topology.', '- Left Hemisphere (Autoregressive 14B/7B + LoRA): Writes sequential Rust logic & unit tests.', '- Bidirectional Feedback: Compiler/test failures route spatial bottlenecks back to NCM', '  to re-solve new seeds, while syntax/logic errors route to the Autoregressive Coder.']
  - `def __init__(self, deck)`
  - `def execute_with_feedback(self, project_name, mission, min_spawns, max_rounds)`

### `main.tscn`
- **Size:** 196 bytes | **Lines:** 6 | **SHA-256:** 9c51b382229c

### `ncm_coprocessor.py`
- **Size:** 867 bytes | **Lines:** 21 | **SHA-256:** 4472aa02a2ba
- **Imports:** os, pickle, time
- **Class `NCMCoprocessor`**: ['Parallel Spatial & Constraint Coprocessor powered by Stanford Next-Concept Modeling (NCM).', 'Generates verified spatial grids and cross-file interface locks in parallel.']
  - `def __init__(self, checkpoint_pkl)`
  - `def generate_spatial_grid(self, seed_idx) -> str`

### `ncm_proposer.py`
- **Size:** 8,519 bytes | **Lines:** 164 | **SHA-256:** 8061ba50d4b9
- **Imports:** json, os, phase2_fusion, re, shutil, subprocess, tempfile
- **Constants:** SYSTEM
- **Function `def _man(a, b)`**
- **Function `def make_tasks(bp)`**
- **Function `def build_prompt(bp, t)`**
- **Function `def extract_code(text)`**
- **Function `def verify(bp, t, code, timeout)`**
- **Function `def log_entry(bp, t, code, path)`**
- **Function `def run(solve, seeds, out)`**: ['solve(system, user) -> raw text. Plug in your Nemotron call from distill.py.']
- **Function `def nemotron_solve(system, user)`**
- **Function `def run_parallel(solve, seeds, out, workers)`**: ['Same as run(), but calls the API in several threads and skips prompts already in `out` (safe to resume).']

### `ncm_tasks_v2.py`
- **Size:** 3,851 bytes | **Lines:** 73 | **SHA-256:** 2e090fa54e05
- **Imports:** collections
- **Function `def _grid(bp)`**
- **Function `def _wall(v)`**
- **Function `def _bfs(grid, start, goal)`**
- **Function `def _reach(grid, start)`**
- **Function `def _man(a, b)`**
- **Function `def extra(bp)`**

### `ncm_tasks_v3.py`
- **Size:** 9,602 bytes | **Lines:** 173 | **SHA-256:** 6363b5e4307f
- **Imports:** collections, ncm_tasks_v2
- **Constants:** N, DIRS
- **Function `def _open_nb(grid, r, c)`**
- **Function `def _components(grid, br, bc)`**
- **Function `def _clear_line(grid, a, b)`**
- **Function `def _knock(grid, pos, d, force)`**
- **Function `def _tup(p)`**
- **Function `def extra(bp)`**

### `ncm_tasks_v4.py`
- **Size:** 2,177 bytes | **Lines:** 45 | **SHA-256:** 89e913c04310
- **Constants:** METRICS, MODES
- **Function `def _dist(metric, a, b)`**
- **Function `def _solve(sp, ob, metric, mode)`**
- **Function `def params(si)`**
- **Function `def extra(bp)`**

### `ncm_verified.jsonl`
- **Size:** 374,544 bytes | **Lines:** 238 | **SHA-256:** b6cf29c51013

### `ncm_verified_v3.jsonl`
- **Size:** 838,669 bytes | **Lines:** 427 | **SHA-256:** 9ee449f227d6

### `ncm_verified_v4.jsonl`
- **Size:** 303,781 bytes | **Lines:** 124 | **SHA-256:** 58a6882b8c7f

### `phase2_fusion.py`
- **Size:** 2,707 bytes | **Lines:** 60 | **SHA-256:** c8fc43de5b5e
- **Imports:** os, pickle, random
- **Class `LiveNCMCoprocessor`**: ['Phase 2 Upgrade: Generates full 9x9 constraint-verified spatial grids', '(9 spawn points, 9 objectives, and balanced cover pillars) for the Cyberdeck.']
  - `def __init__(self, checkpoint_pkl)`
  - `def generate_spatial_grid(self, seed_idx) -> str`
  - `def generate_arena_blueprint(self, seed_idx) -> dict`

### `PhysicsTest.gd`
- **Size:** 666 bytes | **Lines:** 24 | **SHA-256:** a9887f13a93f
- **Symbols & Entrypoints:**
  - `extends Node3D`
  - `func _ready():`
  - `var my_sphere = Sphere.new()`
  - `var my_pillar = Pillar.new()`
  - `var move_vector = Vector3(3, 0, 0)`
  - `var will_collide = TitanPhysics.swept_sphere_vs_pillar_collision(my_sphere, my_pillar, move_vector)`

### `project.godot`
- **Binary/Large Asset:** 296 bytes | **SHA-256:** 6ddf842da4f7

### `rage_4lang_architect.py`
- **Size:** 6,582 bytes | **Lines:** 115 | **SHA-256:** 2db13c277e7b
- **Imports:** ast_memory, auto_sync, os, phase2_fusion, self_trainer, subprocess, torch
- **Function `def ask_polyglot(deck, lang, role, prompt, max_tokens) -> str`**
- **Function `def build_rage_class_engine(deck, project_name)`**

### `run_14b_architect.py`
- **Size:** 3,240 bytes | **Lines:** 61 | **SHA-256:** 10d0b12681a9
- **Imports:** ast_memory, auto_sync, os, phase2_fusion, self_trainer, shutil, subprocess, torch, transformers
- **Constants:** MODEL_ID, RULES
- **Function `def run_14b_build(project_name, mission)`**

### `run_32b_upgrade.py`
- **Size:** 2,684 bytes | **Lines:** 57 | **SHA-256:** 68ea1fd4490b
- **Imports:** ast_memory, auto_sync, os, phase2_fusion, self_trainer, subprocess, tiered_brain
- **Constants:** RULES
- **Function `def build_with_32b_brain(project_name, mission)`**

### `self_trainer.py`
- **Size:** 1,932 bytes | **Lines:** 45 | **SHA-256:** 76df7919c950
- **Imports:** ast_memory, json, os, phase2_fusion
- **Constants:** DATASET_PATH
- **Function `def log_verified_build(mission, verified_code, project_root)`**
- **Function `def seed_from_current_engine()`**

### `SESSION_STATE.md`
- **Size:** 346 bytes | **Lines:** 6 | **SHA-256:** 7089577dec13

### `smart_router.py`
- **Size:** 2,830 bytes | **Lines:** 81 | **SHA-256:** a1b35555fb48
- **Imports:** cloud_brain, contextlib, torch
- **Class `TitanSmartRouter`**
  - `def __init__(self, deck, local_char_limit)`
  - `def _ensure_local_deck(self)`
  - `def _generate_local(self, system_prompt, user_prompt, language, max_new_tokens) -> str`
  - `def generate(self, system_prompt, user_prompt, language, is_multi_file, is_compiler_fix, force_local, force_cloud) -> str`

### `state.db`
- **Binary/Large Asset:** 1,970 bytes | **SHA-256:** 5e2a81026c1f

### `tiered_brain.py`
- **Size:** 3,063 bytes | **Lines:** 70 | **SHA-256:** f2a5e88504e5
- **Imports:** gc, os, peft, rich.console, shutil, torch, transformers
- **Class `TieredCyberdeckBrain`**
  - `def __init__(self, initial_tier)`
  - `def _clear_vram_and_disk_cache(self)`
  - `def load_tier(self, tier)`
  - `def generate(self, role, system_rules, prompt, tier, max_tokens) -> str`

### `Titan14BPhysicsCore/Cargo.lock`
- **Binary/Large Asset:** 163 bytes | **SHA-256:** 67c1a703f405

### `Titan14BPhysicsCore/Cargo.toml`
- **Size:** 90 bytes | **Lines:** 6 | **SHA-256:** db5c438c95f3

### `Titan14BPhysicsCore/src/arena_map.rs`
- **Size:** 302 bytes | **Lines:** 4 | **SHA-256:** 36cb49721516
- **Symbols & Entrypoints:**
  - `pub const ARENA_SPAWNS: [(usize, usize); 9] = [(0, 2), (1, 8), (2, 5), (3, 1), (4, 7), (5, 4), (6, 0), (7, 6),`
  - `pub const ARENA_OBJECTIVES: [(usize, usize); 9] = [(0, 3), (1, 0), (2, 6), (3, 2), (4, 8), (5, 5), (6, 1), (7,`
  - `pub const COVER_PILLAR_COUNT: usize = 18;`

### `Titan14BPhysicsCore/src/main.rs`
- **Size:** 2,042 bytes | **Lines:** 88 | **SHA-256:** 19a6ff658dcd
- **Symbols & Entrypoints:**
  - `fn compute_state_hash(s: &[u8]) -> String {`
  - `struct Sphere {`
  - `struct Pillar {`
  - `fn sphere_pillar_collision(sphere: &Sphere, pillar: &Pillar) -> bool {`
  - `fn rollback_state_hash(state: &[u8]) -> String {`
  - `fn test_sphere_pillar_collision() {`
  - `fn test_rollback_state_hash() {`
  - `fn main() {`

### `Titan32BPhysicsCore/Cargo.lock`
- **Binary/Large Asset:** 163 bytes | **SHA-256:** 7edf335ccfe4

### `Titan32BPhysicsCore/Cargo.toml`
- **Size:** 213 bytes | **Lines:** 10 | **SHA-256:** edaa8a9a82d3

### `Titan32BPhysicsCore/src/arena_map.rs`
- **Size:** 302 bytes | **Lines:** 4 | **SHA-256:** 36cb49721516
- **Symbols & Entrypoints:**
  - `pub const ARENA_SPAWNS: [(usize, usize); 9] = [(0, 2), (1, 8), (2, 5), (3, 1), (4, 7), (5, 4), (6, 0), (7, 6),`
  - `pub const ARENA_OBJECTIVES: [(usize, usize); 9] = [(0, 3), (1, 0), (2, 6), (3, 2), (4, 8), (5, 5), (6, 1), (7,`
  - `pub const COVER_PILLAR_COUNT: usize = 18;`

### `Titan32BPhysicsCore/src/lib.rs`
- **Size:** 1,176 bytes | **Lines:** 48 | **SHA-256:** be02a98363ba
- **Symbols & Entrypoints:**
  - `pub struct Sphere {`
  - `pub struct Pillar {`
  - `pub struct TitanPhysics {`
  - `impl TitanPhysics {`
  - `pub fn swept_sphere_vs_pillar_collision(`
  - `struct TitanPhysicsExtension;`

### `Titan32BPhysicsCore/src/main.rs`
- **Size:** 4,056 bytes | **Lines:** 108 | **SHA-256:** 3d61de3cbaab
- **Symbols & Entrypoints:**
  - `struct Sphere {`
  - `struct Pillar {`
  - `fn swept_sphere_vs_pillar_collision(sphere: &Sphere, pillar: &Pillar, move_vector: (f32, f32, f32)) -> bool {`
  - `fn rollback_state_hash(state: &[(f32, f32, f32)]) -> u64 {`
  - `fn main() {`
  - `fn test_swept_sphere_vs_pillar_collision() {`
  - `fn test_swept_sphere_vs_pillar_collision_boundary() {`
  - `fn test_rollback_state_hash() {`
  - `fn test_steam_achievement_unlock() {`

### `Titan32BPhysicsCore/TitanPhysics.gdextension`
- **Binary/Large Asset:** 327 bytes | **SHA-256:** 73d2a32028e2

### `titan_engine_lora/adapter_config.json`
- **Size:** 1,137 bytes | **Lines:** 48 | **SHA-256:** fa0428b75e2f

### `titan_engine_lora/adapter_model.safetensors`
- **Binary/Large Asset:** 40,400,200 bytes | **SHA-256:** be311ad6aacf

### `titan_engine_lora/chat_template.jinja`
- **Binary/Large Asset:** 2,507 bytes | **SHA-256:** cd8e9439f057

### `titan_engine_lora/README.md`
- **Size:** 5,260 bytes | **Lines:** 210 | **SHA-256:** f1c27e104dbd

### `titan_engine_lora/tokenizer.json`
- **Binary/Large Asset:** 11,422,166 bytes | **SHA-256:** 6b4360dd6a18

### `titan_engine_lora/tokenizer_config.json`
- **Size:** 4,869 bytes | **Lines:** 214 | **SHA-256:** 58b17d3ebca9

### `titan_rage_studio.py`
- **Size:** 7,261 bytes | **Lines:** 144 | **SHA-256:** c66317161ba0
- **Imports:** gradio, json, math, os, phase2_fusion, plotly.graph_objects, urllib.request
- **Constants:** BASE_DIR
- **Function `def ask_frontier_coder(layer, prompt) -> str`**
- **Function `def render_3d_viewport(seed, anim_name, sun, rain, px, pz, frame_idx)`**
- **Function `def bake_anim(name, spd, lift, seed, sun, rain, px, pz, frame_idx)`**

### `TitanBidirectionalArena/Cargo.lock`
- **Binary/Large Asset:** 167 bytes | **SHA-256:** 3a88fbffc287

### `TitanBidirectionalArena/Cargo.toml`
- **Size:** 94 bytes | **Lines:** 6 | **SHA-256:** 8b647537a3ad

### `TitanBidirectionalArena/src/arena_map.rs`
- **Size:** 310 bytes | **Lines:** 4 | **SHA-256:** ed29b1f2515d
- **Symbols & Entrypoints:**
  - `pub const ARENA_SPAWNS: [(usize, usize); 9] = [(0, 4), (1, 1), (2, 7), (3, 3), (4, 0), (5, 6), (6, 2), (7, 8),`
  - `pub const ARENA_OBJECTIVES: [(usize, usize); 9] = [(0, 8), (1, 5), (2, 2), (3, 7), (4, 4), (5, 1), (6, 6), (7,`
  - `pub const COVER_PILLAR_COUNT: usize = 18;`

### `TitanBidirectionalArena/src/main.rs`
- **Size:** 1,700 bytes | **Lines:** 59 | **SHA-256:** f284b025c50b
- **Symbols & Entrypoints:**
  - `pub const ARENA_SPAWNS: [(usize, usize); 9] = [(0, 4), (1, 1), (2, 7), (3, 3), (4, 0), (5, 6), (6, 2), (7, 8),`
  - `pub const ARENA_OBJECTIVES: [(usize, usize); 9] = [(0, 8), (1, 5), (2, 2), (3, 7), (4, 4), (5, 1), (6, 6), (7,`
  - `pub const COVER_PILLAR_COUNT: usize = 18;`
  - `struct Player {`
  - `fn update_physics(players: &mut [Player]) {`
  - `fn main() {`
  - `fn test_arena_spawns_length() {`
  - `fn test_physics_tick() {`

### `TitanCombatCore/Cargo.lock`
- **Binary/Large Asset:** 159 bytes | **SHA-256:** c24bf3286afa

### `TitanCombatCore/Cargo.toml`
- **Size:** 86 bytes | **Lines:** 6 | **SHA-256:** 99aca261d51d

### `TitanCombatCore/shaders/main.wgsl`
- **Size:** 318 bytes | **Lines:** 8 | **SHA-256:** d188a85911db
- **Symbols & Entrypoints:**
  - `struct Camera { view_proj: mat4x4<f32> };`
  - `@vertex fn vs_main(@location(0) pos: vec3<f32>) -> @builtin(position) vec4<f32> {`
  - `@fragment fn fs_main() -> @location(0) vec4<f32> {`

### `TitanCombatCore/src/arena_map.rs`
- **Size:** 238 bytes | **Lines:** 4 | **SHA-256:** c773ac11a271
- **Symbols & Entrypoints:**
  - `pub const ARENA_SPAWNS: [(usize, usize); 3] = [(0, 0), (1, 7), (2, 3)];`
  - `pub const ARENA_OBJECTIVES: [(usize, usize); 3] = [(0, 2), (1, 8), (2, 4)];`
  - `pub const COVER_PILLAR_COUNT: usize = 6;`

### `TitanCombatCore/src/main.rs`
- **Size:** 1,894 bytes | **Lines:** 71 | **SHA-256:** cfaf381c8f08
- **Symbols & Entrypoints:**
  - `struct Projectile {`
  - `struct Entity {`
  - `struct World {`
  - `impl World {`
  - `fn new() -> Self {`
  - `fn update(&mut self) {`
  - `fn check_collision(&self, position: (usize, usize)) -> bool {`
  - `fn spawn_projectile(&mut self, position: (usize, usize), velocity: (isize, isize)) {`
  - `fn main() {`

### `TitanCombatCore/steam_build.vdf`
- **Binary/Large Asset:** 135 bytes | **SHA-256:** 6addbacc392a

### `TitanEnemyAI/Cargo.lock`
- **Binary/Large Asset:** 156 bytes | **SHA-256:** aefe1ce4b7fa

### `TitanEnemyAI/Cargo.toml`
- **Size:** 83 bytes | **Lines:** 6 | **SHA-256:** 98f6a2329dc2

### `TitanEnemyAI/shaders/main.wgsl`
- **Size:** 318 bytes | **Lines:** 8 | **SHA-256:** d188a85911db
- **Symbols & Entrypoints:**
  - `struct Camera { view_proj: mat4x4<f32> };`
  - `@vertex fn vs_main(@location(0) pos: vec3<f32>) -> @builtin(position) vec4<f32> {`
  - `@fragment fn fs_main() -> @location(0) vec4<f32> {`

### `TitanEnemyAI/src/arena_map.rs`
- **Size:** 238 bytes | **Lines:** 4 | **SHA-256:** c773ac11a271
- **Symbols & Entrypoints:**
  - `pub const ARENA_SPAWNS: [(usize, usize); 3] = [(0, 0), (1, 7), (2, 3)];`
  - `pub const ARENA_OBJECTIVES: [(usize, usize); 3] = [(0, 2), (1, 8), (2, 4)];`
  - `pub const COVER_PILLAR_COUNT: usize = 6;`

### `TitanEnemyAI/src/main.rs`
- **Size:** 2,015 bytes | **Lines:** 88 | **SHA-256:** 58bbc97a4829
- **Symbols & Entrypoints:**
  - `struct Position {`
  - `struct Velocity {`
  - `struct State {`
  - `struct Enemy {`
  - `impl Enemy {`
  - `fn new(position: Position) -> Self {`
  - `fn update(&mut self) {`
  - `fn patrol(&mut self) {`
  - `fn seek_cover(&mut self) {`
  - `fn move_enemy(&mut self) {`
  - `fn log_achievement(achievement_name: &str) {`
  - `fn main() {`

### `TitanEnemyAI/steam_build.vdf`
- **Binary/Large Asset:** 132 bytes | **SHA-256:** 6feb2f201808

### `TitanGrapplePhysics/Cargo.lock`
- **Binary/Large Asset:** 163 bytes | **SHA-256:** 1182bdf4501b

### `TitanGrapplePhysics/Cargo.toml`
- **Size:** 90 bytes | **Lines:** 6 | **SHA-256:** bcb9bb1cf2fd

### `TitanGrapplePhysics/shaders/main.wgsl`
- **Size:** 318 bytes | **Lines:** 8 | **SHA-256:** d188a85911db
- **Symbols & Entrypoints:**
  - `struct Camera { view_proj: mat4x4<f32> };`
  - `@vertex fn vs_main(@location(0) pos: vec3<f32>) -> @builtin(position) vec4<f32> {`
  - `@fragment fn fs_main() -> @location(0) vec4<f32> {`

### `TitanGrapplePhysics/src/arena_map.rs`
- **Size:** 238 bytes | **Lines:** 4 | **SHA-256:** c773ac11a271
- **Symbols & Entrypoints:**
  - `pub const ARENA_SPAWNS: [(usize, usize); 3] = [(0, 0), (1, 7), (2, 3)];`
  - `pub const ARENA_OBJECTIVES: [(usize, usize); 3] = [(0, 2), (1, 8), (2, 4)];`
  - `pub const COVER_PILLAR_COUNT: usize = 6;`

### `TitanGrapplePhysics/src/main.rs`
- **Size:** 2,157 bytes | **Lines:** 90 | **SHA-256:** 1cb9b6dbf20b
- **Symbols & Entrypoints:**
  - `const GRAVITY: f32 = -9.81;`
  - `const JUMP_STRENGTH: f32 = 10.0;`
  - `const COYOTE_TIME: f32 = 0.1;`
  - `const DASH_COOLDOWN: f32 = 1.0;`
  - `const GRAPPLE_SPEED: f32 = 20.0;`
  - `struct Player {`
  - `impl Player {`
  - `fn new() -> Self {`
  - `fn update(&mut self, dt: f32) {`
  - `fn jump(&mut self) {`
  - `fn dash(&mut self, direction: (f32, f32)) {`
  - `fn main() {`

### `TitanGrapplePhysics/steam_build.vdf`
- **Binary/Large Asset:** 139 bytes | **SHA-256:** 5cf03a164a6c

### `TitanLootEconomy/Cargo.lock`
- **Binary/Large Asset:** 160 bytes | **SHA-256:** d83cfa555855

### `TitanLootEconomy/Cargo.toml`
- **Size:** 87 bytes | **Lines:** 6 | **SHA-256:** 6ec6897ed095

### `TitanLootEconomy/shaders/main.wgsl`
- **Size:** 318 bytes | **Lines:** 8 | **SHA-256:** d188a85911db
- **Symbols & Entrypoints:**
  - `struct Camera { view_proj: mat4x4<f32> };`
  - `@vertex fn vs_main(@location(0) pos: vec3<f32>) -> @builtin(position) vec4<f32> {`
  - `@fragment fn fs_main() -> @location(0) vec4<f32> {`

### `TitanLootEconomy/src/arena_map.rs`
- **Size:** 238 bytes | **Lines:** 4 | **SHA-256:** c773ac11a271
- **Symbols & Entrypoints:**
  - `pub const ARENA_SPAWNS: [(usize, usize); 3] = [(0, 0), (1, 7), (2, 3)];`
  - `pub const ARENA_OBJECTIVES: [(usize, usize); 3] = [(0, 2), (1, 8), (2, 4)];`
  - `pub const COVER_PILLAR_COUNT: usize = 6;`

### `TitanLootEconomy/src/main.rs`
- **Size:** 993 bytes | **Lines:** 43 | **SHA-256:** d010b26c7375
- **Symbols & Entrypoints:**
  - `struct Inventory {`
  - `impl Inventory {`
  - `fn new() -> Self {`
  - `fn drop_resource(&mut self, amount: u32) {`
  - `fn upgrade_weapon(&mut self, weapon_name: &str) {`
  - `fn main() {`

### `TitanLootEconomy/steam_build.vdf`
- **Binary/Large Asset:** 136 bytes | **SHA-256:** 6a3f1f192bbc

### `TitanMultiplayerSync/Cargo.lock`
- **Binary/Large Asset:** 164 bytes | **SHA-256:** 1365983ff858

### `TitanMultiplayerSync/Cargo.toml`
- **Size:** 91 bytes | **Lines:** 6 | **SHA-256:** 832a05283cfb

### `TitanMultiplayerSync/shaders/main.wgsl`
- **Size:** 318 bytes | **Lines:** 8 | **SHA-256:** d188a85911db
- **Symbols & Entrypoints:**
  - `struct Camera { view_proj: mat4x4<f32> };`
  - `@vertex fn vs_main(@location(0) pos: vec3<f32>) -> @builtin(position) vec4<f32> {`
  - `@fragment fn fs_main() -> @location(0) vec4<f32> {`

### `TitanMultiplayerSync/src/arena_map.rs`
- **Size:** 238 bytes | **Lines:** 4 | **SHA-256:** c773ac11a271
- **Symbols & Entrypoints:**
  - `pub const ARENA_SPAWNS: [(usize, usize); 3] = [(0, 0), (1, 7), (2, 3)];`
  - `pub const ARENA_OBJECTIVES: [(usize, usize); 3] = [(0, 2), (1, 8), (2, 4)];`
  - `pub const COVER_PILLAR_COUNT: usize = 6;`

### `TitanMultiplayerSync/src/main.rs`
- **Size:** 1,606 bytes | **Lines:** 65 | **SHA-256:** f87b02574998
- **Symbols & Entrypoints:**
  - `const MAX_SNAPSHOTS: usize = 10;`
  - `const PLAYERS: usize = 4;`
  - `struct Player {`
  - `struct Snapshot {`
  - `struct Game {`
  - `impl Game {`
  - `fn new() -> Self {`
  - `fn take_snapshot(&mut self) {`
  - `fn rollback(&mut self, steps: usize) {`
  - `fn main() {`

### `TitanMultiplayerSync/steam_build.vdf`
- **Binary/Large Asset:** 140 bytes | **SHA-256:** e9f64b93a6a4

### `titanrage_distilled_dataset.jsonl`
- **Size:** 64,303 bytes | **Lines:** 33 | **SHA-256:** 1a8098478776

### `TitanRAGE_Engine/animations/tactical_sprint.anim.json`
- **Size:** 4,554 bytes | **Lines:** 1 | **SHA-256:** 69406732df49

### `TitanRAGE_Engine/Cargo.lock`
- **Binary/Large Asset:** 160 bytes | **SHA-256:** b1541219db2f

### `TitanRAGE_Engine/Cargo.toml`
- **Size:** 87 bytes | **Lines:** 6 | **SHA-256:** 31636b61fb9d

### `TitanRAGE_Engine/physics/active_ragdoll.cpp`
- **Size:** 1,914 bytes | **Lines:** 66 | **SHA-256:** 21ffce93ad30
- **Symbols & Entrypoints:**
  - `double calculateTorque(const SpringDamper& sd, double displacement) {`
  - `void stepRagdollJoint(Joint& joint, double dt) {`
  - `void stepVehicleWheel(Wheel& wheel, double dt) {`
  - `int main() {`

### `TitanRAGE_Engine/physics/motion_matching.cpp`
- **Size:** 2,138 bytes | **Lines:** 43 | **SHA-256:** 827f46f22cd2
- **Symbols & Entrypoints:**
  - `void generate_custom_animation(const std::string& name, float speed, float stride_height, const std::string& o`
  - `int main() {`

### `TitanRAGE_Engine/scripts/crowd_traffic.lua`
- **Size:** 630 bytes | **Lines:** 14 | **SHA-256:** 999ba63e1e69
- **Symbols & Entrypoints:**
  - `function CrowdDirector:update_city_sector(gunshots_fired, rain_intensity)`

### `TitanRAGE_Engine/scripts/mission_director.lua`
- **Size:** 3,569 bytes | **Lines:** 83 | **SHA-256:** 8dca4cfd5626
- **Symbols & Entrypoints:**
  - `function updateWantedLevel(newLevel)`
  - `function updateFlankingState(newState)`
  - `function handleStateTransitions()`
  - `function selfTest()`

### `TitanRAGE_Engine/shaders/rage_atmosphere.wgsl`
- **Size:** 797 bytes | **Lines:** 17 | **SHA-256:** f791e1afad96
- **Symbols & Entrypoints:**
  - `struct EnvUniforms { sun_dir: vec3<f32>, rain_wetness: f32, time: f32 };`
  - `fn vs_main(@location(0) pos: vec3<f32>) -> @builtin(position) vec4<f32> {`
  - `fn fs_main(@location(0) world_pos: vec3<f32>, @location(1) normal: vec3<f32>) -> @location(0) vec4<f32> {`

### `TitanRAGE_Engine/shaders/volumetric_pbr.wgsl`
- **Size:** 1,515 bytes | **Lines:** 46 | **SHA-256:** 8afd673be9ca
- **Symbols & Entrypoints:**
  - `fn vs_main(@builtin(vertex_index) vertexIndex : u32) -> @builtin(position) vec4<f32> {`
  - `fn fs_main() -> @location(0) vec4<f32> {`

### `TitanRAGE_Engine/src/arena_map.rs`
- **Size:** 558 bytes | **Lines:** 11 | **SHA-256:** 59d234fb96b0
- **Symbols & Entrypoints:**
  - `pub const ARENA_SPAWNS: [(usize, usize); 9] = [(0, 7), (1, 4), (2, 1), (3, 6), (4, 3), (5, 0), (6, 5), (7, 2),`
  - `pub const ARENA_OBJECTIVES: [(usize, usize); 9] = [(0, 2), (1, 8), (2, 5), (3, 1), (4, 7), (5, 4), (6, 0), (7,`
  - `pub const COVER_PILLAR_COUNT: usize = 18;`
  - `pub fn compute_state_hash(data: &[u8]) -> String {`

### `TitanRAGE_Engine/src/main.rs`
- **Size:** 928 bytes | **Lines:** 35 | **SHA-256:** 0c39391283d0
- **Symbols & Entrypoints:**
  - `fn main() {`
  - `fn test_sector_streaming() {`
  - `fn test_compute_state_hash() {`

### `TitanRAGE_Godot4/scripts/heli_ai.gd`
- **Size:** 863 bytes | **Lines:** 29 | **SHA-256:** ace48a4fa5a0
- **Symbols & Entrypoints:**
  - `extends Node3D`
  - `var _angle: float = 0.0`
  - `func _process(delta: float) -> void:`
  - `var target_pos: Vector3 = target.global_transform.origin`
  - `var desired_pos: Vector3 = target_pos + Vector3(`

### `TitanRAGE_Godot4/scripts/player.gd`
- **Size:** 2,291 bytes | **Lines:** 67 | **SHA-256:** 141fb2cf3ecc
- **Symbols & Entrypoints:**
  - `extends CharacterBody3D`
  - `var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")`
  - `var bob_time: float = 0.0`
  - `var default_mesh_pos: Vector3`
  - `func _ready() -> void:`
  - `func _physics_process(delta: float) -> void:`
  - `var current_speed: float = sprint_speed if Input.is_action_pressed("shift") else walk_speed`
  - `var input_dir := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")`
  - `var direction := (transform.basis * Vector3(input_dir.x, 0, input_dir.y)).normalized()`
  - `func _apply_bobbing(delta: float) -> void:`
  - `var is_moving: bool = velocity.length() > 0.1 and is_on_floor()`
  - `var target_pos_y: float = default_mesh_pos.y + sin(bob_time * bob_freq) * bob_amp`
  - `var target_pos_x: float = default_mesh_pos.x + cos(bob_time * bob_freq * 0.5) * bob_amp`

### `train_lora.py`
- **Size:** 3,051 bytes | **Lines:** 95 | **SHA-256:** b77e5a203cb6
- **Imports:** datasets, json, os, torch, transformers, trl, unsloth, unsloth.chat_templates
- **Constants:** DATASET_PATH, OUTPUT_LORA, BASE_MODEL, MAX_SEQ_LENGTH
- **Function `def train_cartridge_lora()`**

### `upgrade_pipeline_v2.py`
- **Size:** 4,512 bytes | **Lines:** 96 | **SHA-256:** 5305d37bfca2
- **Imports:** datasets, json, os, peft, torch, transformers
- **Constants:** DATASET_PATH, OUTPUT_LORA, BASE_MODEL
- **Function `def tokenize_chat(ex)`**

### `upgrade_titan_rage_studio.py`
- **Size:** 6,184 bytes | **Lines:** 134 | **SHA-256:** 542b52a0932b
- **Imports:** auto_sync, json, kaggle_secrets, os, subprocess, urllib.request
- **Constants:** BASE_DIR

### `upgrade_v1_1.py`
- **Size:** 1,681 bytes | **Lines:** 44 | **SHA-256:** 533c9af40eb3
- **Imports:** os
- **Constants:** WORK_DIR