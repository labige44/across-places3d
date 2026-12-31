// Draws the cars of loaders/three/traffic.js on the roads of a place, seen from above, as a moving SVG.
// node tools/traffic_picture.mjs examples/9-paris-etoile [cars] [half size in metres] [middle x] [middle z]
// Writes traffic.svg in the folder of the example, from its places3d.json and its roads.json.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const [folder, cars = 90, size = 150, middleX = 0, middleZ = 0] = process.argv.slice(2);
const source = readFileSync(new URL('../loaders/three/traffic.js', import.meta.url), 'utf8');
const { Traffic } = await import('data:text/javascript;base64,' + Buffer.from(source).toString('base64'));
const roads = JSON.parse(readFileSync(join(folder, 'roads.json'), 'utf8')), place = JSON.parse(readFileSync(join(folder, 'places3d.json'), 'utf8')).properties;

const SECONDS = 24, STEP = 0.4, half = +size, [left, top] = [middleX - half, middleZ - half * 0.6];
const { lat, lon } = roads.origin, east = 111320 * Math.cos(lat * Math.PI / 180);
const metres = ([x, y]) => [(x - lon) * east, (lat - y) * 111200];
const near = (points, by = 25) => points.some(([x, z]) => Math.abs(x - middleX) < half + by && Math.abs(z - middleZ) < half * 0.6 + by);
const path = (points) => 'M' + points.map((p) => p.map((v) => +v.toFixed(1)).join(' ')).join('L');
const rings = (geometry) => geometry?.type === 'Polygon' ? geometry.coordinates : geometry?.type === 'MultiPolygon' ? geometry.coordinates.flat() : [];
const shapes = (items) => items.map((item) => rings(item.geometry).map((r) => r.map(metres))).filter((r) => r.length && near(r[0])).map((r) => r.map((one) => path(one) + 'Z').join('')).join('');

const out = [`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${left} ${top} ${2 * half} ${half * 1.2}" width="1200" height="720" role="img">`,
  `<title>${place.name}: traffic on the ${roads.side}, roundabouts turn ${roads.roundabouts}</title>`, `<rect x="${left}" y="${top}" width="${2 * half}" height="${half * 1.2}" fill="#e4e1da"/>`];
const green = place.areas?.filter((a) => /park|garden|grass|lawn|green|flower/.test(a.kind)) ?? [];
if (green.length) out.push(`<path d="${shapes(green)}" fill="#cfe0bd"/>`);
const drawn = roads.roads.filter((r) => !r.tunnel && near(r.line)).sort((a, b) => b.rank - a.rank);
for (const road of drawn) out.push(`<path d="${path(road.line)}" fill="none" stroke="#5a5d64" stroke-width="${road.width}" stroke-linejoin="round" stroke-linecap="round"/>`);
const marks = roads.lanes.filter((l) => l.index > 1 && near(l.line)).map((l) => {  // the line between a lane and the one nearer to the kerb
  const other = roads.lanes.find((o) => o.road === l.road && o.index === l.index - 1 && o.id.at(-2) === l.id.at(-2) && o.line.length === l.line.length);
  return other ? path(l.line.map((p, i) => [(p[0] + other.line[i][0]) / 2, (p[1] + other.line[i][1]) / 2])) : '';
}).join('');
out.push(`<path d="${marks}" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width=".25" stroke-dasharray="3 5"/>`);
out.push(`<path d="${shapes(place.buildings ?? [])}" fill="#c9bda9" stroke="#a89a83" stroke-width=".4" fill-rule="evenodd"/>`);

const traffic = new Traffic(roads, { cars: +cars, seed: 3 }), seen = new Map(), colors = ['#d43c2f', '#f2f2ee', '#2f62b5', '#23262b', '#e0b13a', '#8b939c'];
traffic.step(1);
for (let i = 0; i < 30; i++) traffic.step(1);
const frames = Math.round(SECONDS / STEP);
const lights = roads.lanes.map((l) => traffic.lanes.get(l.id)).filter((l) => l?.stops.some((s) => s.kind === 'traffic_light') && near([l.path.points.at(-1)], 0)).map((lane) => ({ lane, spots: lane.stops.filter((s) => s.kind === 'traffic_light').map((s) => lane.path.at(s.distance)), colors: [] }));
for (let frame = 0; frame <= frames; frame++) {
  for (const car of traffic.cars) (seen.get(car) ?? seen.set(car, []).get(car)).push([frame, car.x, car.z, car.heading + 90]);
  for (const light of lights) light.colors.push({ green: '#38b24a', amber: '#f0a020', red: '#e0322b' }[traffic.light(light.lane)]);
  traffic.step(STEP);
}
for (const { spots, colors: list, lane } of lights) {
  const changes = list.map((c, i) => [c, i]).filter(([c, i]) => !i || c !== list[i - 1]);
  const moves = changes.length > 1 ? `<animate attributeName="stroke" calcMode="discrete" dur="${SECONDS}s" repeatCount="indefinite" values="${changes.map(([c]) => c).join(';')}" keyTimes="${changes.map(([, i]) => +(i / frames).toFixed(3)).join(';')}"/>` : '';
  for (const [x, z, ux, uz] of spots) out.push(`<path d="M${(x - uz * lane.width / 2.3).toFixed(1)} ${(z + ux * lane.width / 2.3).toFixed(1)}L${(x + uz * lane.width / 2.3).toFixed(1)} ${(z - ux * lane.width / 2.3).toFixed(1)}" stroke-width=".9" stroke="${list[0]}">${moves}</path>`);
}
let number = 0;
for (const spots of seen.values()) {
  if (!near(spots.map(([, x, z]) => [x, z]), 0)) continue;
  let turn = spots[0][3];
  for (const spot of spots) { turn += ((spot[3] - turn) % 360 + 540) % 360 - 180; spot[3] = turn; }  // the short way round
  const times = spots.map(([frame]) => +(frame / frames).toFixed(3)), whole = spots.length > frames;
  if (times[0] > 0) { times.unshift(0); spots.unshift(spots[0]); }
  if (times.at(-1) < 1) { times.push(1); spots.push(spots.at(-1)); }
  const key = `dur="${SECONDS}s" repeatCount="indefinite" keyTimes="${times.join(';')}"`;
  const shown = whole ? '' : `<animate attributeName="opacity" calcMode="discrete" dur="${SECONDS}s" repeatCount="indefinite" values="0;1;0" keyTimes="0;${Math.max(times[1] === undefined ? 0 : times.find((t, i) => i && t > 0 && spots[i] !== spots[0]) ?? 0.001, 0.001)};${Math.min(times.at(-2), 0.999)}"/>`;
  out.push(`<g><animateTransform attributeName="transform" type="translate" ${key} values="${spots.map((s) => `${s[1].toFixed(1)} ${s[2].toFixed(1)}`).join(';')}"/>${shown}<g><animateTransform attributeName="transform" type="rotate" ${key} values="${spots.map((s) => Math.round(s[3])).join(';')}"/><rect x="-2.15" y="-.95" width="4.3" height="1.9" rx=".5" fill="${colors[number++ % colors.length]}"/><path d="M.5-.75h.7v1.5h-.7zM-1.3-.7h.5v1.4h-.5z" fill="#16181c"/></g></g>`);
}
out.push(`<text x="${left + half * 0.03}" y="${top + half * 1.17}" font-family="sans-serif" font-size="${half * 0.035}" fill="#333" stroke="#fff" stroke-width="${half * 0.008}" paint-order="stroke">© ${place.sources?.map((s) => s.name).join(', ') ?? ''}</text></svg>`);
writeFileSync(join(folder, 'traffic.svg'), out.join('\n') + '\n');
console.log(join(folder, 'traffic.svg'), Math.round(out.join('\n').length / 1024) + ' KB', number + ' cars');
