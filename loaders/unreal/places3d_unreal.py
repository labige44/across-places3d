"""places3d.json in the editor of Unreal Engine 5. MIT licence.
https://github.com/labige44/across-places3d

NOT TRIED IN UNREAL YET. Its positions are checked outside of the engine. Try it first with
examples/8-placement and compare with its expected.json, then tell us: https://github.com/labige44/across-places3d/issues

Needs the plugins "Python Editor Script Plugin" and "Interchange" (on by default since 5.4).

1. Write the list of positions, with the models beside it:
     python3 places3d.py placements places3d.json -o placements.json
2. In Unreal: Tools > Execute Python Script, or in the console of the editor:
     py "C:/path/places3d_unreal.py" "C:/path/placements.json"

1 unit = 1 centimetre, +X east, +Y south, +Z up.
"""
import json
import math
import os
import sys


def to_unreal(thing):
    """One line of the list, as (location in centimetres, yaw in degrees, scale).

    The importer turns the glTF axes (x, y, z) into (x, z, y) x 100. A positive yaw is clockwise seen from above, like a heading.
    """
    east, up, south = thing["position"]
    ox, oy, oz = (v * thing["scale"] for v in thing["adjustOffset"])
    angle = math.radians(thing["heading"])
    east += ox * math.cos(angle) - oz * math.sin(angle)
    south += ox * math.sin(angle) + oz * math.cos(angle)
    return (east * 100, south * 100, (up + oy) * 100), thing["heading"] + thing["adjustHeading"], thing["scale"] * thing["adjustScale"]


def load(path, content="/Game/Places"):
    import unreal

    with open(path, encoding="utf-8") as handle:
        place = json.load(handle)
    folder = os.path.dirname(os.path.abspath(path))
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    meshes, credits = {}, []
    for thing in place["things"]:
        if thing["node"] or "://" in thing["url"]:
            why = "is one node of a file" if thing["node"] else "is online: download it first"
            unreal.log_warning(f"places3d: {thing['id']} {why}. places3d.py assemble writes everything in one file.")
            continue
        file = os.path.join(folder, thing["url"])
        if file not in meshes:
            task = unreal.AssetImportTask()
            task.filename = file
            task.destination_path = content + "/" + os.path.splitext(os.path.basename(file))[0]
            task.automated = True
            task.replace_existing = True
            task.save = True
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            found = [unreal.load_asset(name) for name in unreal.EditorAssetLibrary.list_assets(task.destination_path)]
            meshes[file] = [asset for asset in found if isinstance(asset, unreal.StaticMesh)]
        if not meshes[file]:
            unreal.log_warning(f"places3d: {thing['id']} cannot be opened: {file}. Compressed? places3d.py assemble writes it plain.")
        (x, y, z), yaw, scale = to_unreal(thing)
        for mesh in meshes[file]:
            actor = actors.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
            actor.set_actor_scale3d(unreal.Vector(scale, scale, scale))
            actor.set_actor_label(thing["id"])
            actor.set_folder_path(place["name"])
        credits += [credit for credit in thing["credits"] if credit not in credits]
    unreal.log("places3d: credits to show: " + "; ".join(credits))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Give the path of the list made by: places3d.py placements places3d.json -o placements.json")
    load(sys.argv[1])
