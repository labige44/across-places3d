// Tests of loaders/three/traffic.js. Run: node tools/test_traffic.mjs
// Cars drive for 200 seconds in two cities and a hamlet. They must keep moving, on their side, under the limit,
// stop at red lights and stop signs, and stay apart. Twice a second, each car is compared with all the others.
import { readFileSync } from 'node:fs';

const root = new URL('..', import.meta.url);
const read = (path) => readFileSync(new URL(path, root), 'utf8');
const { Traffic } = await import('data:text/javascript;base64,' + Buffer.from(read('loaders/three/traffic.js')).toString('base64'));
let failures = 0;
const check = (name, good, detail = '') => {
  console.log((good ? 'ok    ' : 'FAIL  ') + name + (good ? '' : ': ' + detail));
  failures += !good;
};

const LONG = 4.3, WIDE = 1.8;
const corners = (car) => { const h = car.heading * Math.PI / 180; return { x: car.x, z: car.z, along: [-Math.sin(h), Math.cos(h)], across: [Math.cos(h), Math.sin(h)] }; };
const touch = (one, two) => {  // do two rectangles overlap?
  const [a, b] = [corners(one), corners(two)];
  return [a.along, a.across, b.along, b.across].every((axis) => {
    const half = (c) => Math.abs(axis[0] * c.along[0] + axis[1] * c.along[1]) * LONG / 2 + Math.abs(axis[0] * c.across[0] + axis[1] * c.across[1]) * WIDE / 2;
    return Math.abs((a.x - b.x) * axis[0] + (a.z - b.z) * axis[1]) <= half(a) + half(b);
  });
};

for (const [name, folder, cars] of [['Paris', '9-paris-etoile', 120], ['London', '10-london-trafalgar', 80], ['the hamlet', '7-every-field', 8]]) {
  const data = JSON.parse(read(`examples/${folder}/roads.json`)), traffic = new Traffic(data, { cars });
  const red = new Map(), signs = new Map();
  let fast = 0, jumped = 0, ran = 0, touched = 0, seen = 0, metres = 0, longest = 0;
  const begun = traffic.cars.length;
  for (let tick = 0; tick < 2000; tick++) {
    const before = new Map(traffic.cars.map((car) => [car, [car.way, car.s]]));
    traffic.step(0.1);
    for (const lane of traffic.lanes.values()) if (traffic.light(lane) === 'red') red.set(lane, (red.get(lane) ?? 0) + 0.1); else red.delete(lane);
    for (const car of traffic.cars) {
      metres += car.speed * 0.1;
      longest = Math.max(longest, car.waited);
      fast += car.speed > car.way.limit * 1.05 + 1;
      const [way, s] = before.get(car) ?? [];
      if (way !== car.way || !way.stops) continue;
      for (const stop of way.stops) {
        if (stop.kind === 'stop' && car.speed < 0.3) signs.set(car, stop);
        if (s + LONG / 2 < stop.distance + 0.6 && car.s + LONG / 2 >= stop.distance + 0.6) {
          jumped += stop.kind === 'traffic_light' && red.get(way) > 1;
          ran += stop.kind === 'stop' && signs.get(car) !== stop;
        }
      }
    }
    if (tick % 5) continue;
    seen += traffic.cars.length;
    traffic.cars.forEach((a, i) => { touched += traffic.cars.slice(i + 1).some((b) => Math.abs(a.x - b.x) < 5 && Math.abs(a.z - b.z) < 5 && touch(a, b)); });
  }
  console.log(`      ${name}: ${begun} cars, ${traffic.left} left the map, ${(metres / 1000).toFixed(0)} km driven, ${touched} touches in ${seen} looks, longest wait ${longest.toFixed(0)} s`);
  check(`${name}: the road is full from the start`, begun >= cars * 0.9, String(begun));
  check(`${name}: cars come and go`, traffic.left > cars && traffic.cars.length >= cars * 0.9, String(traffic.left));
  check(`${name}: nobody waits for ever`, longest < 120, longest.toFixed(0) + ' s');
  check(`${name}: nobody drives faster than the limit`, fast < seen / 1000, String(fast));
  check(`${name}: nobody runs a red light`, jumped === 0, String(jumped));
  check(`${name}: everybody stops at the stop signs`, ran === 0, String(ran));
  check(`${name}: cars stay apart, but for one look in a thousand`, touched <= seen / 1000, `${touched} of ${seen}`);
}

const again = () => { const t = new Traffic(JSON.parse(read('examples/9-paris-etoile/roads.json')), { cars: 40, seed: 7 }); for (let i = 0; i < 300; i++) t.step(0.1); return t.cars.map((c) => [c.x, c.z]).join(); };
check('the same seed gives the same traffic', again() === again());
console.log(failures ? `\n${failures} failures` : '\nAll good');
process.exit(failures ? 1 : 0);
