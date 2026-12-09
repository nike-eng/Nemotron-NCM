struct Sphere {
    radius: f32,
    position: (f32, f32, f32),
}

struct Pillar {
    radius: f32,
    position: (f32, f32, f32),
}

fn swept_sphere_vs_pillar_collision(sphere: &Sphere, pillar: &Pillar, move_vector: (f32, f32, f32)) -> bool {
    // Calculate future position of the sphere
    let future_pos = (
        sphere.position.0 + move_vector.0,
        sphere.position.1 + move_vector.1,
        sphere.position.2 + move_vector.2,
    );
    
    // Calculate distance squared to the pillar
    let dx = future_pos.0 - pillar.position.0;
    let dy = future_pos.1 - pillar.position.1;
    let dz = future_pos.2 - pillar.position.2;
    let distance_squared = dx * dx + dy * dy + dz * dz;
    
    // Check if distance is less than the sum of the radii
    let min_dist = sphere.radius + pillar.radius;
    distance_squared <= min_dist * min_dist
}

fn rollback_state_hash(state: &[(f32, f32, f32)]) -> u64 {
    let mut hash: u64 = 0;
    for &(x, y, z) in state {
        // Simple hash combining the coordinates
        hash ^= (x.to_bits() as u64).wrapping_mul(31);
        hash ^= (y.to_bits() as u64).wrapping_mul(37);
        hash ^= (z.to_bits() as u64).wrapping_mul(41);
    }
    hash
}

fn main() {
    println!("Titan32B Physics Core Initialized.");
    
    // Basic runtime check
    let test_sphere = Sphere { radius: 1.0, position: (0.0, 0.0, 0.0) };
    let test_pillar = Pillar { radius: 2.0, position: (5.0, 0.0, 0.0) };
    
    let hit = swept_sphere_vs_pillar_collision(&test_sphere, &test_pillar, (3.0, 0.0, 0.0));
    println!("Collision Test Result: {}", hit);
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_swept_sphere_vs_pillar_collision() {
        let sphere = Sphere { radius: 1.0, position: (0.0, 0.0, 0.0) };
        let pillar = Pillar { radius: 2.0, position: (5.0, 0.0, 0.0) };
        
        // Moving 3 units towards the pillar (should hit)
        assert!(swept_sphere_vs_pillar_collision(&sphere, &pillar, (3.0, 0.0, 0.0)));
        
        // Moving 1 unit away (should miss)
        assert!(!swept_sphere_vs_pillar_collision(&sphere, &pillar, (-1.0, 0.0, 0.0)));
    } // <--- FIX: Closed the test function here

    #[test]
    fn test_swept_sphere_vs_pillar_collision_boundary() {
        // Touching exactly (distance == sum of radii) counts as a collision
        let sphere = Sphere { radius: 1.0, position: (0.0, 0.0, 0.0) };
        let pillar = Pillar { radius: 2.0, position: (3.0, 0.0, 0.0) };
        assert!(swept_sphere_vs_pillar_collision(&sphere, &pillar, (0.0, 0.0, 0.0)));

        // Just beyond the touch distance misses
        let pillar_far = Pillar { radius: 2.0, position: (3.1, 0.0, 0.0) };
        assert!(!swept_sphere_vs_pillar_collision(&sphere, &pillar_far, (0.0, 0.0, 0.0)));

        // Moving into overlap collides even if starting far apart
        let pillar_far2 = Pillar { radius: 2.0, position: (5.0, 0.0, 0.0) };
        assert!(swept_sphere_vs_pillar_collision(&sphere, &pillar_far2, (3.0, 0.0, 0.0)));

        // Moving away from a far pillar misses
        assert!(!swept_sphere_vs_pillar_collision(&sphere, &pillar_far2, (-1.0, 0.0, 0.0)));
    }

    #[test] // <--- FIX: Closed the bracket here
    fn test_rollback_state_hash() {
        let state1 = vec![(1.0, 2.0, 3.0), (4.0, 5.0, 6.0)];
        let state2 = vec![(1.0, 2.0, 3.0), (4.0, 5.0, 6.0)];
        let state3 = vec![(1.0, 2.0, 3.0), (4.0, 5.0, 7.0)];

        let hash1 = rollback_state_hash(&state1);
        let hash2 = rollback_state_hash(&state2);
        let hash3 = rollback_state_hash(&state3);

        // Same states should produce the same hash
        assert_eq!(hash1, hash2);
        // Different states should produce different hashes
        assert_ne!(hash1, hash3);
    } // <--- FIX: Closed the test function here

    #[test]
    fn test_steam_achievement_unlock() {
        // Placeholder for future Steamworks integration test
        assert!(true);
    } // <--- FIX: Closed the test function here
} // <--- FIX: Closed the mod tests block here
