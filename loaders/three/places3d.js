// places3d.json in three.js. Copy this file into your project. MIT licence.
// https://github.com/labige44/across-places3d
//
//   import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
//   import { loadPlace } from './places3d.js';
//   const { world, credits, missing } = await loadPlace('https://…/places3d.json', new GLTFLoader());
//   scene.add(world);
//
// groundAt: (x, z) => height of your ground there, in metres, to stand things on a slope.
// quality: 'light', 'normal' (default), 'detailed', or 'auto': detailed from near, light from far.
//
// 1 unit = 1 metre, +X east, +Y up, +Z south.
import { Box3, Group, LOD, Vector3 } from 'three';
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

// The model of a thing in another quality, or nothing when nobody made it.
// A quality says its file. The rest, licence, credits, zero and correction, is as in the model.
export function inQuality(thing, model, wanted) {
  const other = model.qualities?.[wanted];
  if (!other) return list(thing.variants).find((one) => one.role === wanted)?.model;
  const { qualities, requires, triangles, bytes, sha256, ...same } = model;
  return { ...same, ...other };
}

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
// groundAt: the height of your own ground at a point. A bridge (ground.fit: over) keeps the altitude of its file.
export function placements(file, { centre, inside = false, altitudes = false, groundAt } = {}) {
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
  const lift = ({ anchor, ground }, x, z) => {
    const known = Number.isFinite(anchor.altitude) ? anchor.altitude - base : undefined;
    if (groundAt) return ground?.fit === 'over' && known !== undefined ? known : groundAt(x, z);
    return altitudes ? (known ?? 0) : 0;
  };

  for (const thing of [{ id: 'terrain', ...place.terrain }, ...list(place.areas), ...list(place.ways)]) {
    if (thing.model) add(thing, thing.model, ox, oz);
  }
  let found = false;
  for (const building of buildings) {
    const [x, z] = toMetres(building.anchor, from);
    const ground = lift(building, x, z);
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
      add(item, item.model, x, z, lift(item, x, z) + (item.y ?? 0), item.heading, item.scale);
    } else if (item.model.origin === 'place') add(item, item.model, ox, oz);
    for (const [lon, lat, own] of list(item.repeat)) {
      const [x, z] = toMetres({ lon, lat }, from);
      add(item, item.model, x, z, (groundAt ? groundAt(x, z) : 0) + (item.y ?? 0), own ?? item.heading, item.scale);
    }
  }
  // The whole place in one file: one or the other, never both.
  if (!found && place.model) add({ id: 'place' }, place.model, ox, oz);
  return out;
}

// loader: a GLTFLoader, with the decoders that model.requires asks for (Draco, Meshopt, KTX2).
// centre: the { lat, lon } of the zero of your world. Default: the origin of the place.
// near, far: with quality 'auto', detailed within `near` times the biggest side of the thing, light beyond `far` times.
export async function loadPlace(address, loader, options = {}) {
  const answer = await fetch(address);
  if (!answer.ok) throw new Error(`${address}: ${answer.status}`);
  const world = new Group();
  const credits = new Set();
  const missing = [];
  const files = new Map();
  const { quality = 'normal', near = 2, far = 10 } = options;

  // One file, put right by `adjust`: scale, turn, move.
  async function put(model) {
    const url = new URL(model.url, new URL(address, globalThis.location?.href)).href;
    if (!files.has(url)) files.set(url, loader.loadAsync(url).then((gltf) => gltf.scene));
    const scene = await files.get(url);
    scene.updateMatrixWorld(true);
    let chosen = scene;
    if (model.node) {
      chosen = null;
      scene.traverse((node) => { if (!chosen && (node.userData.name ?? node.name) === model.node) chosen = node; });
      if (!chosen) throw new Error(`no node named "${model.node}"`);
    }
    const copy = clone(chosen);
    if (model.node) { // what the parents of the node do to it still counts
      copy.matrixAutoUpdate = false;
      copy.matrix.copy(chosen.matrixWorld);
    }
    const adjust = model.adjust ?? {};
    const fixed = new Group();
    fixed.add(copy);
    fixed.scale.setScalar(adjust.scale ?? 1);
    fixed.rotation.y = toRotation(adjust.heading);
    fixed.position.set(...(adjust.offset ?? [0, 0, 0]));
    return fixed;
  }

  // The thing in this quality, or nothing when nobody made it.
  async function only(thing, model, wanted) {
    const other = inQuality(thing, model, wanted);
    try {
      return other && (await put(other));
    } catch (error) {
      missing.push(`${thing.id}, ${wanted}: ${error.message}`);
    }
  }

  // The same thing three times: three.js shows one of them, from how far the camera stands.
  async function levels(thing, model, scale) {
    const normal = await put(model);
    const others = { detailed: await only(thing, model, 'detailed'), light: await only(thing, model, 'light') };
    if (!others.detailed && !others.light) return normal;
    const size = Math.max(...(model.size ?? new Box3().setFromObject(normal).getSize(new Vector3()).toArray())) * scale;
    const lod = new LOD();
    if (others.detailed) lod.addLevel(others.detailed, 0);
    lod.addLevel(normal, others.detailed ? near * size : 0, 0.05);
    if (others.light) lod.addLevel(others.light, far * size, 0.05);
    return lod;
  }

  for (const { thing, model, position, heading, scale } of placements(await answer.json(), options)) {
    if (!model.license) {
      missing.push(`${thing.id}: no licence, not to be reused`);
      continue;
    }
    let fixed; // 1. the model, put right
    try {
      fixed = quality === 'auto' ? await levels(thing, model, scale) : (await only(thing, model, quality)) ?? (await put(model));
    } catch (error) {
      missing.push(`${thing.id}: ${error.message}`);
      continue;
    }
    const placed = new Group(); // 2. heading, 3. place
    placed.add(fixed);
    placed.name = thing.id;
    placed.scale.setScalar(scale);
    placed.rotation.y = toRotation(heading);
    placed.position.set(...position);
    world.add(placed);
    for (const credit of model.credits ?? []) credits.add(typeof credit === 'string' ? credit : credit.name);
  }
  return { world, credits: [...credits], missing: [...new Set(missing)] };
}
