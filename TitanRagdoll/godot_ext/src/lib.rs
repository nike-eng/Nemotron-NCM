//! Thin Godot wrapper over the pure `titan_ragdoll` crate.
//! All physics lives (and is unit-tested) in the core crate; this file only converts types.
use godot::prelude::*;
use titan_ragdoll as core;

#[derive(GodotClass)]
#[class(base=RefCounted)]
pub struct TitanJoint {
    base: Base<RefCounted>,
    params: core::JointParams,
    state: core::JointState,
}

#[godot_api]
impl IRefCounted for TitanJoint {
    fn init(base: Base<RefCounted>) -> Self {
        Self {
            base,
            params: core::JointParams {
                inertia: 1.0,
                kp: 100.0,
                kd: core::critical_damping(100.0, 1.0),
                max_torque: 200.0,
                min_angle: -std::f64::consts::PI,
                max_angle: std::f64::consts::PI,
            },
            state: core::JointState { angle: 0.0, velocity: 0.0 },
        }
    }
}

#[godot_api]
impl TitanJoint {
    /// Set stiffness/inertia and use critical damping.
    #[func]
    fn configure(&mut self, kp: f64, inertia: f64, max_torque: f64, min_angle: f64, max_angle: f64) {
        self.params = core::JointParams {
            inertia,
            kp,
            kd: core::critical_damping(kp, inertia),
            max_torque,
            min_angle,
            max_angle,
        };
    }

    /// Advance one physics step toward `target` (radians). Returns the new angle.
    #[func]
    fn step(&mut self, target: f64, dt: f64) -> f64 {
        self.state = core::step_joint(self.state, &self.params, target, dt);
        self.state.angle
    }

    #[func]
    fn get_angle(&self) -> f64 {
        self.state.angle
    }

    #[func]
    fn get_velocity(&self) -> f64 {
        self.state.velocity
    }

    #[func]
    fn reset(&mut self, angle: f64) {
        self.state = core::JointState { angle, velocity: 0.0 };
    }
}

#[derive(GodotClass)]
#[class(no_init, base=RefCounted)]
pub struct TitanBalance {
    base: Base<RefCounted>,
}

#[godot_api]
impl TitanBalance {
    /// True if the ground-projected centre of mass lies inside the contacts' convex hull.
    /// Pass ground-plane (x, z) as Vector2.
    #[func]
    fn is_balanced(com: Vector2, contacts: PackedVector2Array) -> bool {
        let pts: Vec<(f64, f64)> = contacts
            .to_vec()
            .iter()
            .map(|v| (v.x as f64, v.y as f64))
            .collect();
        core::is_balanced((com.x as f64, com.y as f64), &pts)
    }
}

struct TitanRagdollExtension;

#[gdextension]
unsafe impl ExtensionLibrary for TitanRagdollExtension {}
