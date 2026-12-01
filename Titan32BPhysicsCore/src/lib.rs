use godot::prelude::*;

// Expose the Sphere struct to Godot
#[derive(GodotClass)]
#[class(no_init, base=RefCounted)] // <--- FIX ADDED HERE
pub struct Sphere {
    #[export]
    pub radius: f32,
    #[export]
    pub position: Vector3,
}

#[godot_api]
impl Sphere {
    #[func]
    fn new(radius: f32, position: Vector3) -> Gd<Self> {
        Gd::from_object(Self { radius, position })
    }
}

// Expose the Pillar struct to Godot
#[derive(GodotClass)]
#[class(no_init, base=RefCounted)] // <--- FIX ADDED HERE
pub struct Pillar {
    #[export]
    pub radius: f32,
    #[export]
    pub position: Vector3,
}

#[godot_api]
impl Pillar {
    #[func]
    fn new(radius: f32, position: Vector3) -> Gd<Self> {
        Gd::from_object(Self { radius, position })
    }
}

// The physics math wrapper exposed to GDScript
#[derive(GodotClass)]
#[class(no_init, base=RefCounted)] // <--- FIX ADDED HERE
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
        
        // Calculate future position
        let future_pos = sphere_bind.position + move_vector;
        
        // Basic swept distance check
        let distance = future_pos.distance_to(pillar_bind.position);
        
        // Check if collision will happen within the next movement tick
        distance <= (sphere_bind.radius + pillar_bind.radius)
    }
}

// Required boilerplate for Godot to initialize the extension
struct TitanPhysicsExtension;

#[gdextension]
unsafe impl ExtensionLibrary for TitanPhysicsExtension {}
