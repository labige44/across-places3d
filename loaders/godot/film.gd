extends SceneTree
## Films a car that follows the lanes of a real place: first in grey, to block the shot, then in colour.
## Across Places 3D, MIT. Tried with Godot 4.8. Explained in docs/FILM.md.
##
##   godot --path any_project --resolution 1280x720 --write-movie shot.avi --fixed-fps 24 -s film.gd -- \
##         world=paris.glb car=car.glb roads=roads.json lanes=first,second,third look=grey
##
## world: made by `assemble --ground`. roads: made by `roads`. lanes: their ids in roads.json, in the order of the trip.
## look: grey or colour. Also: start=0 (metres from the beginning), seconds=7, speed=50 (km/h).

# Where the camera is, in metres from the car: to its right, above the ground, behind. Change these six numbers to change the shot.
const FIRST := Vector3(-15, 19, 34)
const LAST := Vector3(-2.4, 1.5, 9)
const LENS := 48.0  # vertical angle, in degrees

var said := {"look": "grey", "start": "0", "seconds": "7", "speed": "50"}
var path: PackedVector3Array = []
var camera := Camera3D.new()
var car := Node3D.new()
var clock := 0.0

func _initialize() -> void:
	for word in OS.get_cmdline_user_args():
		said[word.get_slice("=", 0)] = word.substr(word.find("=") + 1)
	var lanes := {}
	for lane in JSON.parse_string(FileAccess.get_file_as_string(said["roads"]))["lanes"]:
		lanes[lane["id"]] = lane["line"]
	for id in said["lanes"].split(","):
		for p in lanes[id]:
			var here := Vector3(p[0], 0, p[1])
			if path.is_empty() or here.distance_to(path[-1]) > 1.5:
				path.append(here)
	var grey: bool = said["look"] == "grey"
	var world := open(said["world"])
	root.add_child(world)
	root.add_child(car)
	if "car" in said:
		car.add_child(open(said["car"]))
	if grey:
		for mesh in world.find_children("*", "GeometryInstance3D", true, false):
			mesh.material_override = plain(shade(str(mesh.get_parent().name) + " " + str(mesh.name)))
		for mesh in car.find_children("*", "GeometryInstance3D", true, false):
			mesh.material_override = plain(Color("ff8a3c"))  # the subject stands out
	camera.fov = LENS
	camera.far = 3000
	root.add_child(camera)
	light(Color("d9dbe0") if grey else Color("cfe2f1"))
	root.msaa_3d = Viewport.MSAA_4X

func _process(delta: float) -> bool:
	var part := clampf(clock / float(said["seconds"]), 0, 1)
	var spot := along(float(said["start"]) + clock * float(said["speed"]) / 3.6)
	var go: Vector3 = spot[1]
	var right := Vector3(-go.z, 0, go.x)
	car.position = spot[0]
	car.rotation.y = atan2(go.x, go.z)  # our cars look south in their own file
	var from := FIRST.lerp(LAST, smoothstep(0, 1, minf(part * 1.25, 1)))
	camera.position = spot[0] + right * from.x + Vector3.UP * from.y - go * from.z
	camera.look_at(spot[0] + go * 25 + Vector3.UP * 5.5)
	clock += delta
	return part >= 1

func open(file: String) -> Node3D:
	var reader := GLTFDocument.new()
	var state := GLTFState.new()
	if reader.append_from_file(file, state) != OK:
		push_error("Cannot open " + file)
		quit(1)
		return Node3D.new()
	return reader.generate_scene(state)

func along(distance: float) -> Array:
	for i in path.size() - 1:
		var step := path[i].distance_to(path[i + 1])
		if distance <= step or i == path.size() - 2:
			return [path[i].lerp(path[i + 1], distance / step), path[i].direction_to(path[i + 1])]
		distance -= step
	return [Vector3.ZERO, Vector3.FORWARD]

func shade(who: String) -> Color:
	who = who.to_lower()
	for pair in [["marking", 0.95], ["road", 0.42], ["leaves", 0.6], ["trunk", 0.5]]:
		if pair[0] in who:
			return Color(pair[1], pair[1], pair[1])
	return Color(0.78, 0.78, 0.79)

func plain(color: Color) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = color
	paint.roughness = 1
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	return paint

func light(sky: Color) -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40, 48, 0)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 420
	sun.light_energy = 0.8
	root.add_child(sun)
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = sky
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("dfe8f5")
	air.ambient_light_energy = 0.35
	air.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	air.ssao_enabled = true
	var around := WorldEnvironment.new()
	around.environment = air
	root.add_child(around)
