// place3d.json in three.js. Copy this file into your project. MIT licence.
// https://github.com/labige44/across-places3d
//
//   import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
//   import { loadPlace } from './place3d.js';
//   const { world, credits, missing } = await loadPlace('https://…/place3d.json', new GLTFLoader());
//   scene.add(world);
//
// 1 unit = 1 metre, +X east, +Y up, +Z south.
import { Group } from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';

// Metres from a centre: x to the east, z to the south.
export function toMetres({ lat, lon }, centre) {
  const f = (centre.lat * Math.PI) / 180;
  const perLat = 111132.954 - 559.822 * Math.cos(2 * f) + 1.175 * Math.cos(4 * f);
  const perLon = 111412.84 * Math.cos(f) - 93.5 * Math.cos(3 * f) + 0.118 * Math.cos(5 * f);
  return [(lon - centre.lon) * perLon, (centre.lat - lat) * perLat];
}

// Headings are clockwise seen from above. three.js turns the other way.
export const toRotation = (heading = 0) => (-heading * Math.PI) / 180;

const list = (value) => (Array.isArray(value) ? value : []);

function middle(geometry) {
  const points = [];
  const walk = (value) => (typeof value[0] === 'number' ? points.push(value) : value.forEach(walk));
  walk(geometry.coordinates);
  const mean = (k) => points.reduce((sum, p) => sum + p[k], 0) / points.length;
  return { lon: mean(0), lat: mean(1) };
}

// Where every model stands: { thing, model, position: [east, up, south], heading, scale }.
// What has no point of its own keeps the zero of what holds it: a part, a level, a room or a stair
// stands at the anchor of its building; an area, a way or the terrain at the origin of the place.
export function placements(file, { centre, inside = false, altitudes = false } = {}) {
  const place = file.properties;
  if (!place.origin && !file.geometry) return []; // a collection: things to take, that stand nowhere
  const origin = place.origin ?? middle(file.geometry);
  const from = centre ?? origin;
  const [ox, oz] = toMetres(origin, from);
  const out = [];
  const add = (thing, model, x, z, up = 0, heading = 0, scale = 1) => {
    const whole = model.origin === 'place';
    out.push({ thing, model, position: whole ? [ox, 0, oz] : [x, up, z], heading: whole ? 0 : heading, scale });
  };
  const buildings = list(place.buildings);
  const outdoors = list(place.objects);
  const every = [...outdoors, ...buildings.flatMap((b) => list(b.levels).flatMap((level) => list(level.objects)))];
  const filled = (item, seen = []) => {
    const source = item.like && !seen.includes(item.like) && every.find((other) => other.id === item.like);
    if (!source) return item;
    const { id, anchor, at, repeat, geometry, line, room, count, ...copied } = filled(source, [...seen, item.like]);
    return { ...copied, ...item };
  };
  const known = [...buildings, ...outdoors].map((t) => t.anchor?.altitude).filter(Number.isFinite);
  const base = origin.altitude ?? (known.length ? Math.min(...known) : 0);
  const lift = (anchor) => (altitudes ? (anchor.altitude ?? base) - base : 0);

  for (const thing of [{ id: 'terrain', ...place.terrain }, ...list(place.areas), ...list(place.ways)]) {
    if (thing.model) add(thing, thing.model, ox, oz);
  }
  let found = false;
  for (const building of buildings) {
    const [x, z] = toMetres(building.anchor, from);
    const ground = lift(building.anchor);
    const heading = building.heading ?? 0;
    const pieces = building.model
      ? [building]
      : [
          ...list(building.parts),
          ...list(building.circulation),
          ...list(building.levels).flatMap((level) => (level.model ? [level] : list(level.rooms))),
        ].filter((piece) => piece.model);
    for (const piece of pieces) {
      found = true;
      add(piece, piece.model, x, z, ground, heading);
    }
    for (const level of inside ? list(building.levels) : []) {
      for (const item of list(level.objects).map((o) => filled(o)).filter((o) => o.model)) {
        for (const [px, pz, own] of [...(item.at ? [item.at] : []), ...list(item.repeat)]) {
          const a = (heading * Math.PI) / 180;
          const dx = px * Math.cos(a) - pz * Math.sin(a);
          const dz = px * Math.sin(a) + pz * Math.cos(a);
          add(item, item.model, x + dx, z + dz, ground + level.y + (item.y ?? 0), heading + (own ?? item.heading ?? 0), item.scale);
        }
      }
    }
  }
  for (const item of outdoors.map((o) => filled(o)).filter((o) => o.model)) {
    found = true;
    if (item.anchor) {
      const [x, z] = toMetres(item.anchor, from);
      add(item, item.model, x, z, lift(item.anchor) + (item.y ?? 0), item.heading, item.scale);
    } else if (item.model.origin === 'place') add(item, item.model, ox, oz);
    for (const [lon, lat, own] of list(item.repeat)) {
      const [x, z] = toMetres({ lon, lat }, from);
      add(item, item.model, x, z, item.y ?? 0, own ?? item.heading, item.scale);
    }
  }
  // The whole place in one file: one or the other, never both.
  if (!found && place.model) add({ id: 'place' }, place.model, ox, oz);
  return out;
}

// loader: a GLTFLoader, with the decoders that model.requires asks for (Draco, Meshopt, KTX2).
// centre: the { lat, lon } of the zero of your world. Default: the origin of the place.
export async function loadPlace(address, loader, options = {}) {
  const answer = await fetch(address);
  if (!answer.ok) throw new Error(`${address}: ${answer.status}`);
  const world = new Group();
  const credits = new Set();
  const missing = [];
  const files = new Map();
  for (const { thing, model, position, heading, scale } of placements(await answer.json(), options)) {
    if (!model.license) {
      missing.push(`${thing.id}: no licence, not to be reused`);
      continue;
    }
    const url = new URL(model.url, new URL(address, globalThis.location?.href)).href;
    if (!files.has(url)) files.set(url, loader.loadAsync(url).then((gltf) => gltf.scene));
    let copy;
    try {
      const scene = await files.get(url);
      scene.updateMatrixWorld(true);
      let chosen = scene;
      if (model.node) {
        chosen = null;
        scene.traverse((node) => { if (!chosen && (node.userData.name ?? node.name) === model.node) chosen = node; });
        if (!chosen) throw new Error(`no node named "${model.node}"`);
      }
      copy = clone(chosen);
      if (model.node) { // what the parents of the node do to it still counts
        copy.matrixAutoUpdate = false;
        copy.matrix.copy(chosen.matrixWorld);
      }
    } catch (error) {
      missing.push(`${thing.id}: ${error.message}`);
      continue;
    }
    const adjust = model.adjust ?? {};
    const fixed = new Group(); // 1. adjust: scale, turn, move
    fixed.add(copy);
    fixed.scale.setScalar(adjust.scale ?? 1);
    fixed.rotation.y = toRotation(adjust.heading);
    fixed.position.set(...(adjust.offset ?? [0, 0, 0]));
    const placed = new Group(); // 2. heading, 3. place
    placed.add(fixed);
    placed.name = thing.id;
    placed.scale.setScalar(scale);
    placed.rotation.y = toRotation(heading);
    placed.position.set(...position);
    world.add(placed);
    for (const credit of model.credits ?? []) credits.add(typeof credit === 'string' ? credit : credit.name);
  }
  return { world, credits: [...credits], missing };
}
