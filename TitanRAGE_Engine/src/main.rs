// src/main.rs
mod arena_map;
use arena_map::*;

fn main() {
    // Example usage of the arena map functions
    println!("Arena Spawns: {:?}", ARENA_SPAWNS);
    println!("Arena Objectives: {:?}", ARENA_OBJECTIVES);
    println!("Cover Pillar Count: {}", COVER_PILLAR_COUNT);

    let data = b"example_data";
    let hash = compute_state_hash(data);
    println!("State Hash: {}", hash);
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_sector_streaming() {
        // Add your sector streaming tests here
        assert_eq!(ARENA_SPAWNS.len(), 9);
        assert_eq!(ARENA_OBJECTIVES.len(), 9);
        assert_eq!(COVER_PILLAR_COUNT, 18);
    }

    #[test]
        fn test_compute_state_hash() {
        let a = compute_state_hash(b"example_data");
        assert_eq!(a.len(), 16);
        assert_eq!(a, compute_state_hash(b"example_data"));
        assert_ne!(a, compute_state_hash(b"other"));
    }
}
