# TitanRagdoll
- `src/lib.rs` — pure, std-only physics (PD joint, critical damping, torque clamp, joint limits, centre of mass, support-polygon balance). `cargo test`.
- `src/chain.rs` — planar 3-link standing body (shank, thigh, torso) with real multi-body dynamics (mass matrix, Coriolis, gravity), joint PD control with torque limits, and a push-recovery simulation. Included in the 40 tests.
  Gains that work: ankle kp 1500 / kd 150, knee+hip kp 2500 / kd kp/15, max torque 250 N*m recovers pushes up to ~63 N*s (400 N*m: ~98).
  Integrator is semi-implicit Euler: use dt <= 1e-3 with these gains.
- `godot_ext/` — thin Godot wrapper (godot crate 0.2.4): classes `TitanJoint`, `TitanBalance`.
  Build: `cd godot_ext && cargo build`, copy `target/debug/libtitan_ragdoll_godot.so` to your project's `bin/`, put `TitanRagdoll.gdextension` in the project.
  Not yet loaded in a real Godot editor (compiles only).
