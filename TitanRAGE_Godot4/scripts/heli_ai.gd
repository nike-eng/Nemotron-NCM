extends Node3D
@export var target: Node3D
@export var orbit_radius: float = 10.0
@export var orbit_height: float = 5.0
@export var orbit_speed: float = 0.5  # radians per second

var _angle: float = 0.0
onready var _light: SpotLight3D = $SpotLight3D

func _process(delta: float) -> void:
	if target == null:
		return
	
	# Update angle for smooth orbit
	_angle += orbit_speed * delta
	
	# Desired position: circular path around the target, elevated above it
	var target_pos: Vector3 = target.global_transform.origin
	var desired_pos: Vector3 = target_pos + Vector3(
		orbit_radius * cos(_angle),
		orbit_height,
		orbit_radius * sin(_angle)
	)
	
	# Smoothly interpolate position
	global_transform.origin = global_transform.origin.linear_interpolate(desired_pos, 0.1)
	
	# Make the child SpotLight3D always look at the target
	_light.look_at(target_pos, Vector3.UP)