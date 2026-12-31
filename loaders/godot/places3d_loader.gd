class_name Places3DLoader
extends RefCounted
## places3d.json in Godot 4. Copy this file into your project. MIT licence.
## https://github.com/labige44/across-places3d
##
##     var loader := Places3DLoader.new()
##     add_child(loader.load_place("res://places/castle/places3d.json"))
##     print(loader.credits, loader.missing)
##
## 1 unit = 1 metre, +X east, +Y up, +Z south: the axes of Godot are those of the format.
## Models that the file keeps online must be on your disk first: give their folder in `models_folder`.
## Godot 4.8 does not open Draco or Meshopt files. For Meshopt, run
## `places3d.py assemble` first: it writes one plain .glb that Godot imports.

## Zero of your world. Empty: the origin of the place. Otherwise {"lat": …, "lon": …}.
var centre: Dictionary = {}
## Folder of the models that the file keeps online.
var models_folder: String = ""
## With the furniture and the things indoors.
var inside: bool = false
## With the altitudes, instead of flat ground.
var altitudes: bool = false
## Height of your own ground, to stand things on a slope: func(x: float, z: float) -> float.
var ground_at: Callable
## "light", "normal", "detailed", or "auto": detailed from near, light from far.
var quality: String = "normal"
## With "auto": detailed within `near` times the biggest side of a thing, light beyond `far` times.
var near: float = 2.0
var far: float = 10.0

## Filled by load_place: what to show, and what could not be loaded.
var credits: PackedStringArray = []
var missing: PackedStringArray = []

var _objects: Dictionary = {}
var _files: Dictionary = {}


func load_place(path: String) -> Node3D:
	credits.clear()
	missing.clear()
	var world := Node3D.new()
	var file: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not file is Dictionary or not file.get("properties") is Dictionary:
		missing.append("%s: not a places3d.json" % path)
		return world
	world.name = str(file.properties.get("name", "Place")).validate_node_name()
	for item in placements(file):
		var problem := _put(world, item, path.get_base_dir())
		if problem != "":
			missing.append("%s: %s" % [item.id, problem])
	for file_root: Node in _files.values():
		file_root.free()
	_files.clear()
	return world


## Metres from a centre: x to the east, y to the south.
static func to_metres(lat: float, lon: float, from: Dictionary) -> Vector2:
	var f := deg_to_rad(from.lat)
	var per_lat := 111132.954 - 559.822 * cos(2.0 * f) + 1.175 * cos(4.0 * f)
	var per_lon := 111412.84 * cos(f) - 93.5 * cos(3.0 * f) + 0.118 * cos(5.0 * f)
	return Vector2((lon - from.lon) * per_lon, (from.lat - lat) * per_lat)


## Where every model stands: {id, model, position, heading, scale}.
## What has no point of its own keeps the zero of what holds it: a part, a level, a room or a stair
## stands at the anchor of its building; an area, a way or the terrain at the origin of the place.
func placements(file: Dictionary) -> Array[Dictionary]:
	var place: Dictionary = file.properties
	if not place.has("origin") and file.get("geometry") == null:
		return [] # a collection: things to take, that stand nowhere
	var origin: Dictionary = place.origin if place.has("origin") else _middle(file.geometry)
	var from := origin if centre.is_empty() else centre
	var zero := to_metres(origin.lat, origin.lon, from)
	var out: Array[Dictionary] = []
	var buildings: Array = place.get("buildings", [])
	_objects.clear()
	for item: Dictionary in place.get("objects", []):
		_objects[item.id] = item
	for building: Dictionary in buildings:
		for level: Dictionary in building.get("levels", []):
			for item: Dictionary in level.get("objects", []):
				_objects[item.id] = item
	var base := _base(place, origin)

	var on_ground: Array = [place.get("terrain", {}).merged({"id": "terrain"})]
	for thing: Dictionary in on_ground + place.get("areas", []) + place.get("ways", []):
		if thing.has("model"):
			_add(out, thing, thing.model, zero, zero)
	var found := false
	for building: Dictionary in buildings:
		var at := to_metres(building.anchor.lat, building.anchor.lon, from)
		var ground := _lift(building, base, at)
		var heading: float = building.get("heading", 0.0)
		for piece in _pieces(building):
			found = true
			_add(out, piece, piece.model, zero, at, ground, heading)
		if not inside:
			continue
		for level: Dictionary in building.get("levels", []):
			for raw: Dictionary in level.get("objects", []):
				var item := _filled(raw)
				if not item.has("model"):
					continue
				var spots: Array = ([item.at] if item.has("at") else []) + item.get("repeat", [])
				for spot: Array in spots:
					var turned := Vector2(spot[0], spot[1]).rotated(deg_to_rad(heading))
					var own: float = spot[2] if spot.size() > 2 else item.get("heading", 0.0)
					var up: float = ground + level.y + item.get("y", 0.0)
					_add(out, item, item.model, zero, at + turned, up, heading + own, item.get("scale", 1.0))
	for raw: Dictionary in place.get("objects", []):
		var item := _filled(raw)
		if not item.has("model"):
			continue
		found = true
		var high: float = item.get("y", 0.0)
		if item.has("anchor"):
			var at := to_metres(item.anchor.lat, item.anchor.lon, from)
			var lift := _lift(item, base, at)
			_add(out, item, item.model, zero, at, high + lift, item.get("heading", 0.0), item.get("scale", 1.0))
		elif item.model.get("origin") == "place":
			_add(out, item, item.model, zero, zero)
		for spot: Array in item.get("repeat", []):
			var own: float = spot[2] if spot.size() > 2 else item.get("heading", 0.0)
			var at := to_metres(spot[1], spot[0], from)
			var low: float = ground_at.call(at.x, at.y) if ground_at.is_valid() else 0.0
			_add(out, item, item.model, zero, at, high + low, own, item.get("scale", 1.0))
	if not found and place.has("model"):  # the whole place in one file: one or the other, never both
		_add(out, {"id": "place"}, place.model, zero, zero)
	return out


## Height of the zero of a thing. A bridge (ground.fit: over) keeps the altitude of its file.
func _lift(thing: Dictionary, base: float, at: Vector2) -> float:
	var known: bool = thing.anchor.has("altitude")
	var over: bool = thing.get("ground", {}).get("fit", "") == "over"
	if ground_at.is_valid() and not (over and known):
		return ground_at.call(at.x, at.y)
	return thing.anchor.altitude - base if known and (altitudes or ground_at.is_valid()) else 0.0


func _add(out: Array[Dictionary], thing: Dictionary, model: Dictionary, zero: Vector2, at: Vector2, up := 0.0, heading := 0.0, scale := 1.0) -> void:
	var whole: bool = model.get("origin", "anchor") == "place"
	out.append({
		"id": thing.get("id", "place"),
		"model": model,
		"variants": thing.get("variants", []),
		"position": Vector3(zero.x, 0.0, zero.y) if whole else Vector3(at.x, up, at.y),
		"heading": 0.0 if whole else heading,
		"scale": scale,
	})


## The model of a building, or those of its parts, stairs, levels and rooms when it has none.
func _pieces(building: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if building.has("model"):
		out.append(building)
		return out
	var every: Array = building.get("parts", []) + building.get("circulation", [])
	for level: Dictionary in building.get("levels", []):
		every += [level] if level.has("model") else level.get("rooms", [])
	for piece: Dictionary in every:
		if piece.has("model"):
			out.append(piece)
	return out


## An object with what it copies from the one named by `like`.
func _filled(item: Dictionary, seen: Array = []) -> Dictionary:
	var source: String = item.get("like", "")
	if source == "" or source in seen or not _objects.has(source):
		return item
	var copied := _filled(_objects[source], seen + [source]).duplicate()
	for key in ["id", "anchor", "at", "repeat", "geometry", "line", "room", "count"]:
		copied.erase(key)
	return copied.merged(item, true)


func _base(place: Dictionary, origin: Dictionary) -> float:
	if origin.has("altitude"):
		return origin.altitude
	var low := INF
	for thing: Dictionary in place.get("buildings", []) + place.get("objects", []):
		low = minf(low, thing.get("anchor", {}).get("altitude", INF))
	return 0.0 if low == INF else low


func _middle(geometry: Dictionary) -> Dictionary:
	var points: Array = []
	var todo: Array = [geometry.get("coordinates", [])]
	while not todo.is_empty():
		var value: Array = todo.pop_back()
		if value.is_empty():
			continue
		if value[0] is Array:
			todo.append_array(value)
		else:
			points.append(value)
	var sum := [0.0, 0.0]
	for point: Array in points:
		sum[0] += point[0] / points.size()
		sum[1] += point[1] / points.size()
	return {"lon": sum[0], "lat": sum[1]}


## The model of a thing in another quality, or nothing when nobody made it.
## A quality says its file. The rest, licence, credits, zero and correction, is as in the model.
static func in_quality(item: Dictionary, wanted: String) -> Dictionary:
	var other: Dictionary = item.model.get("qualities", {}).get(wanted, {})
	if not other.is_empty():
		return item.model.merged(other, true)
	for one: Dictionary in item.get("variants", []):
		if one.role == wanted:
			return one.model
	return {}


## Loads one thing and puts it in the world. Returns what went wrong, or nothing.
func _put(world: Node3D, item: Dictionary, folder: String) -> String:
	var model: Dictionary = item.model
	if not model.has("license"):
		return "no licence, not to be reused"
	var placed := Node3D.new()  # 2. heading, 3. place
	placed.name = str(item.id).validate_node_name()
	placed.scale = Vector3.ONE * float(item.scale)
	placed.rotation.y = -deg_to_rad(item.heading)
	placed.position = item.position
	placed.set_meta("places3d", item.id)
	var shown := {}  # 1. each quality, put right
	for wanted: String in ["detailed", "light"] if quality == "auto" else [quality]:
		var other := in_quality(item, wanted)
		if other.is_empty():
			continue
		var problem := _fix(placed, other, folder)
		if problem == "":
			shown[wanted] = placed.get_child(-1)
		else:
			missing.append("%s, %s: %s" % [item.id, wanted, problem])
	if quality == "auto" or shown.is_empty():
		var problem := _fix(placed, model, folder)
		if problem != "":
			placed.free()
			return problem
		if not shown.is_empty():
			_by_distance(shown, placed.get_child(-1), model, float(item.scale))
	world.add_child(placed, true)
	for credit: Variant in model.get("credits", []):
		var text: String = credit if credit is String else credit.name
		if not text in credits:
			credits.append(text)
	return ""


## Godot shows one of the qualities, from how far the camera stands. All of them take the box of the
## normal one, so that every piece changes at the same moment.
func _by_distance(others: Dictionary, normal: Node3D, model: Dictionary, size: float) -> void:
	var box := _box(normal, Transform3D.IDENTITY)
	var sides: Array = model.get("size", [box.size.x, box.size.y, box.size.z])
	var biggest: float = sides.max() * size
	var from := near * biggest if others.has("detailed") else 0.0
	var to := far * biggest if others.has("light") else 0.0
	_range(normal, Transform3D.IDENTITY, box, from, to)
	if others.has("detailed"):
		_range(others.detailed, Transform3D.IDENTITY, box, 0.0, from)
	if others.has("light"):
		_range(others.light, Transform3D.IDENTITY, box, to, 0.0)


func _range(node: Node, above: Transform3D, box: AABB, from: float, to: float) -> void:
	var here := above * (node as Node3D).transform if node is Node3D else above
	if node is GeometryInstance3D:
		node.custom_aabb = here.affine_inverse() * box
		node.visibility_range_begin = from
		node.visibility_range_begin_margin = from * 0.05
		node.visibility_range_end = to
		node.visibility_range_end_margin = to * 0.05
	for child in node.get_children():
		_range(child, here, box, from, to)


func _box(node: Node, above: Transform3D) -> AABB:
	var here := above * (node as Node3D).transform if node is Node3D else above
	var box: AABB = here * node.get_aabb() if node is VisualInstance3D else AABB()
	for child in node.get_children():
		var other := _box(child, here)
		if other.has_surface():
			box = box.merge(other) if box.has_surface() else other
	return box


## Loads one file under `placed`, and puts it right. Returns what went wrong, or nothing.
func _fix(placed: Node3D, model: Dictionary, folder: String) -> String:
	var path := _path(model.url, folder)
	if path == "":
		return "%s is online or out of the folder: download it and give models_folder" % model.url
	if not _files.has(path):
		var document := GLTFDocument.new()
		var state := GLTFState.new()
		if document.append_from_file(path, state) != OK:
			return "%s cannot be opened. It may be compressed: use places3d.py assemble" % model.url
		_files[path] = document.generate_scene(state)
	var source: Node = _files[path]
	var chosen: Node = source
	var above := Transform3D.IDENTITY
	if model.has("node"):
		chosen = source.find_child(str(model.node).validate_node_name(), true, false)
		if not chosen is Node3D:
			return "no node named \"%s\"" % model.node
		var parent := chosen.get_parent()
		while parent is Node3D:  # what the parents of the node do to it still counts
			above = parent.transform * above
			parent = parent.get_parent()
	var adjust: Dictionary = model.get("adjust", {})
	var offset: Array = adjust.get("offset", [0.0, 0.0, 0.0])
	var fixed := Node3D.new()  # adjust: scale, turn, move
	var held := Node3D.new()
	held.transform = above
	held.add_child(chosen.duplicate())
	fixed.add_child(held)
	fixed.scale = Vector3.ONE * float(adjust.get("scale", 1.0))
	fixed.rotation.y = -deg_to_rad(adjust.get("heading", 0.0))
	fixed.position = Vector3(offset[0], offset[1], offset[2])
	placed.add_child(fixed)
	return ""


func _path(url: String, folder: String) -> String:
	if url.contains("://"):
		return "" if models_folder == "" else models_folder.path_join(url.get_file().uri_decode())
	var path := folder.path_join(url.uri_decode()).simplify_path()
	return path if path.begins_with(folder.simplify_path()) else ""
