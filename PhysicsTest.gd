extends Node3D

func _ready():
	print("--- Testing Rust Physics Engine ---")
	
	# Create instances of the Rust structs
	var my_sphere = Sphere.new(1.0, Vector3(0, 0, 0))
	var my_pillar = Pillar.new(2.0, Vector3(0.0, 0, 0)) # Moved pillar closer for test
	
	# Move the sphere forward by 3 units
	var move_vector = Vector3(3, 0, 0)
	
	# Call the Rust function
	var will_collide = TitanPhysics.swept_sphere_vs_pillar_collision(my_sphere, my_pillar, move_vector)
	
	if will_collide:
		print("💥 BOOM! The physics engine blocked the movement.")
	else:
		print("✅ Safe to move.")
