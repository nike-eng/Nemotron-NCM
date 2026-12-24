# Project notes (saved 2026-12-22)

## Direction (decided Dec 21-22)
- Not building a RAGE-class engine from scratch. Godot 4 is the real engine; custom Rust (GDExtension) only where Godot does not provide it.
- Long-term R&D goal: Euphoria-style active-ragdoll physics (Unrecord-style *look* is mostly rendering/camera work, a separate track).
- No spending to publish: free launch first (itch.io demo, devlogs), Steam ($100 fee, recoupable after $1,000) later.
- Linux migration for the PC: back up first (strip secrets from notes), try live USB / dual boot first.
- The model never grades itself: Nemotron 3 Ultra is the teacher, a compiler (`rustc --test`) plus expected values computed in Python is the judge.

## Training pipeline results (held-out arenas, seeds 900-905)
| model | score |
|---|---|
| base Qwen2.5-Coder-7B | 81/126 = 64.3% |
| LoRA v3 | 120/126 = 95.2% (only failure: min_assignment_cost 0/6) |
| LoRA v4 | 132/132 = 100.0% (22 task types; scores in results/lora_v4_scores.txt) |

Caveat: all 22 task types are in the training data, so this shows mastery of trained templates on unseen arenas, not general engine-coding skill. Next real test: an unseen task type, or tasks from real crates.
HF repos (private): Nikeeng/titan-engine-lora-v2, -v3, -v4. Never overwrite older ones.
Kaggle-side scripts are in `kaggle/` (v4_cell.py runs everything in a fresh session).
Training data: cyberdeck_verified_dataset.jsonl has only 31 usable examples (one is a truncated line, four are exact duplicates). Dedupe next time.

## What the existing crates really are (audit Dec 22)
- ~11 Rust crates, ~40 functions, 46-160 lines each, 4 crates have a few unit tests, 6 have none.
- TitanRAGE_Engine/physics/active_ragdoll.cpp is a 1-D spring on a "length" (damping term uses displacement not velocity), not a ragdoll. Retire or replace.
- Titan32BPhysicsCore is the only crate wired to Godot (gdext 0.2.4, one function). No compiled `bin/` in the repo, so the GDExtension has never been confirmed to load.

## TitanRagdoll crate (new)
- `src/lib.rs`: PD joint, critical damping, torque clamp, joint limits, centre of mass, support-polygon balance.
- `src/chain.rs`: planar 3-link standing body (shank, thigh, torso), real multi-body dynamics, joint PD with torque limits, push-recovery simulation. 40 tests; nine deliberate bugs were all caught by the tests.
- Working gains: ankle kp 1500 / kd 150, knee+hip kp 2500 / kd kp/15, max torque 250 N*m recovers pushes up to ~63 N*s (400 N*m: ~98). Use dt <= 1e-3 (semi-implicit Euler).
- Limits: 2-D only, no stepping, no knee/hip limits.
- `godot_ext/`: thin gdext 0.2.4 wrapper (TitanJoint, TitanBalance). Compiles; never loaded in a Godot editor.

## Library check (Context7, Dec 22)
- godot (gdext) crate is now 0.5.6: edition 2024, minimum Rust 1.94, feature flags api-4-2 ... api-4-7. This repo uses 0.2.4. The phone's Ubuntu has rustc 1.93.1 (too old for 0.5.x). Decision: stay on 0.2.4 until the PC has a current toolchain; upgrade then (check that the `experimental-wasm` feature used by Titan32BPhysicsCore still exists).
- Godot: Jolt physics was added in 4.4 and is the default for NEW projects from 4.6. Projects made earlier must switch `physics/3d/physics_engine`.
- Godot ragdoll uses PhysicalBoneSimulator3D + PhysicalBone3D (start/stop simulation, per-bone partial simulation, Influence slider). It has no built-in PD "active ragdoll" control: that is what TitanRagdoll would add.
- Android: gdext supports building for aarch64-linux-android with the Android NDK (needs CLANG_PATH and a linker env var; the book names NDK 23.2.8568313, check it against the current Godot). Not practical on a phone. Whether the Godot Android *editor* can load extensions was not answered by the docs: do not rely on it.
- TitanRagdoll core uses only Rust std, so none of the above changes it.

## Security housekeeping (still to do by the owner)
Revoke exposed NVIDIA, OpenRouter and old GitHub tokens; delete the Dec 21 push token; never paste or screenshot keys; run `clear && history -c` after typing a token; strip secrets from the notes file before wiping Windows.
Cancel Kaggle version 6 if still queued.

## Next steps
1. Ragdoll tasks are written (`ncm_tasks_v5.py`, env NCM_V5=1, self-test `selftest5.py`: all reference solutions pass). Still to do: generate the data with Nemotron, retrain, evaluate. `ragdoll_is_balanced` has only 2 distinct task texts and `ragdoll_center_of_mass` 24 (per 60 seeds); the other three are unique per seed.
2. Add stepping to the chain so a bigger push makes the body take a step.
3. First playable slice in Godot (needs the PC): load the GDExtension, one arena, one enemy, one mission.
4. Remove `unsloth_compiled_cache` from the repo history if it is tracked (it is already in .gitignore).
