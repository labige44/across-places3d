# Block a shot for a film or a video

🇫🇷 [En français](fr/FILM.md)

**Blocking** means placing the camera, the people and the cars before making the real images. In grey, with no detail: one looks at the movement, not at the picture. Here the street is the real one, at its real size, so the shot you choose can be made there.

![On the left the shot in grey, with an orange car. On the right the same shot in colour: a car drives up the Champs-Élysées to the Arc de Triomphe](../.github/img/film-blocking.webp)

*Champs-Élysées, Paris, from [one file](../examples/9-paris-etoile/places3d.json). The car follows a real lane, at 47 km/h. Map © OpenStreetMap contributors, ODbL 1.0.*

## Make this one

You need Python and [Godot 4](https://godotengine.org), both free. No other program.

**1. The place, in one 3D file, and its lanes:**

```sh
python3 tools/places3d.py assemble examples/9-paris-etoile/places3d.json --ground -o paris.glb
python3 tools/places3d.py roads examples/9-paris-etoile/places3d.json -o roads.json
```

**2. An empty Godot project.** A folder `shot` with one file in it, `project.godot`, that gives the size of the video:

```ini
config_version=5

[display]
window/size/viewport_width=1280
window/size/viewport_height=720
```

**3. Film**, with [film.gd](../loaders/godot/film.gd). It writes the video by itself:

```sh
godot --path shot --write-movie grey.avi --fixed-fps 24 -s "$PWD/loaders/godot/film.gd" -- \
  world="$PWD/paris.glb" car="$PWD/examples/11-trees-and-cars/models/car_red-v2.glb" roads="$PWD/roads.json" \
  lanes=avenue_des_champs_elysees_2.1b3,avenue_des_champs_elysees.1b3,avenue_des_champs_elysees_4.1b3 \
  start=56 seconds=6.5 speed=47 look=grey
```

Write `look=colour` for the other one. The video is in the `shot` folder.

## Change the shot

| You want | Change |
|---|---|
| another camera | `FIRST` and `LAST` at the top of the file: metres to the right of the car, above the ground, behind it |
| another lens | `LENS`: a small angle brings things near, a big one shows more |
| another street | `lanes`: their names are in `roads.json`, and `next` says which one follows |
| a bike, a runner | `car=` takes any `.glb` whose front looks south, and `speed` in km/h |
| another place | [start from the map](GETTING-STARTED.md): any street in the world |

You prefer Blender? Open `paris.glb` there: one unit is one metre, so the same camera and the same lens frame the same image as on the spot.

## Before you show it

- **Keep the credits.** `assemble` prints them. Put them at the end of the video.
- **Grey says "not finished".** A building without a known height is raised at the middle height around it: `build` names them. Check those that the camera sees.
- **With an AI.** Some video tools take a grey video as a guide for the movement. We have not tried it: [tell us](https://github.com/labige44/across-places3d/issues) what it gives.
