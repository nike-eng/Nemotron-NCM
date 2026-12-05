use godot::prelude::*;

#[derive(GodotClass)]
#[class(init, base=RefCounted)] // <-- CHANGED: Use init instead of no_init
pub struct Sphere {
    #[export]
    pub radius: f32,
    #[export]
    pub position: Vector3,
}

#[derive(GodotClass)]
#[class(init, base=RefCounted)] // <-- CHANGED: Use init instead of no_init
pub struct Pillar {
    #[export]
    pub radius: f32,
    #[export]
    pub position: Vector3,
}

#[derive(GodotClass)]
#[class(no_init, base=RefCounted)] // Keep no_init here, it's just a math helper
pub struct TitanPhysics {
    base: Base<RefCounted>,
}

#[godot_api]
impl TitanPhysics {
    #[func]
    pub fn swept_sphere_vs_pillar_collision(
        sphere: Gd<Sphere>, 
        pillar: Gd<Pillar>, 
        move_vector: Vector3
    ) -> bool {
        let sphere_bind = sphere.bind();
        let pillar_bind = pillar.bind();
        
        let future_pos = sphere_bind.position + move_vector;
        let distance = future_pos.distance_to(pillar_bind.position);
        
        distance <= (sphere_bind.radius + pillar_bind.radius)
    }
}

struct TitanPhysicsExtension;

#[gdextension]
unsafe impl ExtensionLibrary for TitanPhysicsExtension {}
