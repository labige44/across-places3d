// Cars that follow the rules of the road, from the file written by `places3d.py roads`.
// No engine needed: it only gives positions, in metres, x to the east and z to the south.
//
//   const traffic = new Traffic(await (await fetch('roads.json')).json(), { cars: 80 });
//   every frame:  traffic.step(seconds);
//                 for (const car of traffic.cars) { mesh.position.set(car.x, 0, car.z); mesh.rotation.y = -car.heading * Math.PI / 180; }
//                 the nose of the mesh is towards +Z
//
// A car keeps to its lane, on the side of the country, under the limit, behind the car in front.
// It stops at red lights and stop signs, gives way where it must, and never enters a junction it cannot leave.
// Made up: how long the lights last. On a small ring, lights are only for who enters.
// Not done: overtaking, choosing a lane in advance, pedestrians, trams.

const LENGTH = 4.3, ROOM = 1.6, SECONDS = 1.1, SPEED_UP = 2, BRAKE = 2.5;

class Path {
  constructor(points) {
    this.points = points.filter((p, i) => !i || Math.hypot(p[0] - points[i - 1][0], p[1] - points[i - 1][1]) > 0.01);
    this.sums = [0];
    for (let i = 1; i < this.points.length; i++) this.sums.push(this.sums[i - 1] + Math.hypot(this.points[i][0] - this.points[i - 1][0], this.points[i][1] - this.points[i - 1][1]));
    this.length = this.sums.at(-1);
  }

  at(s) {
    if (this.points.length < 2) return [...this.points[0], 0, 1];
    let i = 1;
    while (i < this.points.length - 1 && this.sums[i] < s) i++;
    const [a, b] = [this.points[i - 1], this.points[i]], size = this.sums[i] - this.sums[i - 1];
    const [ux, uz] = [(b[0] - a[0]) / size, (b[1] - a[1]) / size], t = s - this.sums[i - 1];
    return [a[0] + ux * t, a[1] + uz * t, ux, uz];
  }
}

const meets = (a, b) => {  // do two ways through a junction touch?
  for (let s = 0; s <= a.length + 0.99; s += 1) {
    const [x, z] = a.at(Math.min(s, a.length));
    for (let t = 0; t <= b.length + 0.99; t += 1) {
      const [u, w] = b.at(Math.min(t, b.length));
      if (Math.hypot(x - u, z - w) < 2.1) return true;
    }
  }
  return false;
};

const aside = (line, by) => line.map((p, i) => {  // the same line, moved to its right
  const a = line[Math.max(i - 1, 0)], b = line[Math.min(i + 1, line.length - 1)], size = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  return [p[0] - (b[1] - a[1]) / size * by, p[1] + (b[0] - a[0]) / size * by];
});

export class Traffic {
  constructor(data, { cars = 60, seed = 1, green = 16, amber = 3, usual = 30 } = {}) {
    Object.assign(this, { data, wanted: cars, green, amber, seed, time: 0, cars: [], left: 0 });
    const roads = new Map(data.roads.map((r) => [r.id, r]));
    this.junctions = new Map(data.junctions.map((j) => [j.id, { ...j, links: [], lanes: [] }]));
    this.lanes = new Map();
    for (const lane of data.lanes) {
      if (lane.reserved) continue;  // for buses and bikes
      const road = roads.get(lane.road), half = lane.width / 4 * (data.side === 'left' ? -1 : 1);
      const path = new Path(lane.shared ? aside(lane.line, half) : lane.line);  // one lane for both directions: cars squeeze past each other
      this.lanes.set(lane.id, { ...lane, road, path, limit: (road.speed ?? usual) / 3.6, stops: [...(lane.stops ?? [])], cars: [], links: [], claims: new Set() });
    }
    for (const lane of this.lanes.values()) {
      const junction = this.junctions.get(lane.to);
      junction.lanes.push(lane);
      for (const next of lane.next) {
        const to = this.lanes.get(next.lane);
        if (!to) continue;
        const slow = { left: 22, right: 18, enter: 25, exit: 25, u_turn: 10 }[next.turn] ?? 130;
        const link = { from: lane, to, turn: next.turn, path: new Path([lane.path.points.at(-1), ...(next.curve ?? []), to.path.points[0]]), cars: [], claims: new Set(), against: [] };
        link.limit = Math.min(lane.limit, to.limit, slow / 3.6);
        lane.links.push(link);
        junction.links.push(link);
        to.fed = true;
      }
    }
    for (const junction of this.junctions.values()) {
      const { links, lanes } = junction;
      links.forEach((a, i) => links.slice(i + 1).forEach((b) => { if (a.from !== b.from && meets(a.path, b.path)) { a.against.push(b); b.against.push(a); } }));
      let first = null;  // lights: roads that face each other are green together
      for (const lane of lanes.filter((l) => l.stops.some((s) => s.kind === 'traffic_light'))) {
        const [, , ux, uz] = lane.path.at(lane.path.length);
        first ??= [ux, uz];
        lane.phase = Math.abs(ux * first[0] + uz * first[1]) > 0.7 ? 0 : 1;
      }
    }
    for (const lane of this.lanes.values()) if (lane.road.ring && lane.path.length < 30) lane.stops = lane.stops.filter((s) => s.kind !== 'traffic_light');  // on a small ring, lights are for who enters
    for (let again = true, turns = 0; again && turns < 20; turns++) {  // no room to wait before a light or a sign: it moves back, to those who come straight at it
      again = false;
      for (const lane of this.lanes.values()) {
        for (const stop of lane.stops.filter((s) => s.distance < LENGTH + 2 && ['traffic_light', 'stop'].includes(s.kind))) {
          lane.stops.splice(lane.stops.indexOf(stop), 1);
          const before = [...this.lanes.values()].filter((l) => l.links.some((k) => k.to === lane && k.turn === 'straight') && !(l.road.ring && l.path.length < 30) && !l.stops.some((s) => s.kind === 'traffic_light' || s.kind === stop.kind));
          for (const one of before) {
            one.stops.push({ ...stop, distance: one.path.length });
            if (stop.kind === 'traffic_light') one.phase = lane.phase;
          }
          again ||= before.length > 0;
        }
      }
    }
    this.doors = [...this.lanes.values()].filter((l) => !l.fed && l.path.length > 12 && !['service', 'track'].includes(l.road.class));
    if (!this.doors.length) this.doors = [...this.lanes.values()].filter((l) => l.path.length > 20);
    for (let i = 0; i < cars * 6 && this.cars.length < cars; i++) {  // at the start, cars are already everywhere
      const lanes = [...this.lanes.values()], lane = lanes[Math.floor(this.random() * lanes.length)];
      this.add(lane, this.random() * Math.max(lane.path.length - 12, 0) + 3);
    }
  }

  random() {  // the same traffic each time for the same seed
    this.seed = (this.seed * 1664525 + 1013904223) % 4294967296;
    return this.seed / 4294967296;
  }

  light(lane) {
    if (lane.phase === undefined) return 'green';
    const half = this.green + this.amber + 2, t = (this.time + lane.phase * half) % (2 * half);
    return t < this.green ? 'green' : t < this.green + this.amber ? 'amber' : 'red';
  }

  add(lane, s) {
    if (lane.path.length < 8 || s > lane.path.length - 2 || lane.cars.some((c) => Math.abs(c.s - s) < LENGTH + 4)) return;
    const car = { way: lane, s, speed: 0, waited: 0, patience: 30, asked: -1, halted: null, route: [] };
    this.choose(car);
    lane.cars.push(car);
    lane.cars.sort((a, b) => a.s - b.s);
    this.cars.push(car);
    this.show(car);
  }

  choose(car) {  // the next turns, far enough ahead to slow down for them
    let lane = car.route.at(-1)?.to ?? car.way, far = car.route.reduce((sum, l) => sum + l.path.length + l.to.path.length, 0);
    while (far < 60 && lane.links.length) {
      const link = lane.links[Math.floor(this.random() * lane.links.length)];
      car.route.push(link);
      lane = link.to;
      far += link.path.length + lane.path.length;
    }
  }

  show(car) {
    const [x, z, ux, uz] = car.way.path.at(car.s);
    Object.assign(car, { x, z, heading: Math.atan2(-ux, uz) * 180 / Math.PI });
  }

  first(car, link) {  // must this car let others go first?
    const lane = link.from, { rule, lanes } = this.junctions.get(lane.to);
    if (rule === 'lights' || car.waited > 8) return false;
    const [, , ux, uz] = lane.path.at(lane.path.length);
    const gives = (l) => l.stops.some((s) => s.kind === 'stop' || s.kind === 'give_way');
    return lanes.some((other) => {
      const them = other.cars.at(-1);
      if (other === lane || !them?.route[0] || !link.against.includes(them.route[0]) || (other.path.length - them.s) / Math.max(them.speed, 2) > 3.5) return false;
      if (rule === 'roundabout') return !lane.road.ring && !!other.road.ring;
      if (rule === 'signs') return gives(lane) && !gives(other);
      const [, , vx, vz] = other.path.at(other.path.length);
      return this.data.unsigned === 'right' && ux * vz - uz * vx < -0.5;  // they come from the right
    });
  }

  enters(car) {  // may it go through the next junction, up to a place where it can wait?
    const run = [];
    for (const link of car.route) {
      run.push(link);
      if (link.to.path.length > LENGTH + 3) break;
    }
    if (run.every((link) => link.claims.has(car))) return true;
    const { to } = run.at(-1), ahead = to.cars[0];
    const room = !to.links.length ? Infinity : ahead ? ahead.s + ahead.speed * 1.5 : to.path.length + LENGTH;  // off the map, there is always room
    const spare = to.road.ring && !run[0].from.road.ring ? 2 : 1;  // who enters a ring leaves a gap, or the ring locks itself
    const fits = !(ahead || to.claims.size) || (to.claims.size + spare) * (LENGTH + ROOM) + LENGTH / 2 <= room;
    Object.assign(car, { asked: this.time, run, fits });
    if (!fits || this.patient.some((o) => o !== car && o.waited > car.waited && (o.run.at(-1).to === to || (o.fits && o.run.some((l) => run.some((m) => l.against.includes(m))))))) return false;  // they have waited longer
    for (const link of run) {
      const front = link.from.cars.at(-1);
      if ((front && front !== car) || link.against.some((o) => o.claims.size) || this.first(car, link)) return false;
    }
    for (const link of run) link.claims.add(car);
    to.claims.add(car);
    return true;
  }

  push(car) {  // how much to press the pedal, in m/s2
    const { way, route } = car, onLane = !!way.links, front = car.s + LENGTH / 2;
    let want = way.limit, gap = Infinity, ahead = 0;
    const obstacle = (distance, speed = 0) => { if (distance < gap) { gap = distance; ahead = speed; } };
    const mates = way.cars, leader = mates[mates.indexOf(car) + 1];
    const end = way.path.length - front;
    if (leader) obstacle(leader.s - car.s - LENGTH, leader.speed);
    let far = -car.s, seen = !!leader, held = false;
    for (const next of [way, ...(onLane ? [] : [way.to]), ...route.flatMap((l) => [l, l.to])]) {  // what comes, up to 60 m
      if (far > 60) break;
      if (next !== way) {
        want = Math.min(want, Math.sqrt(next.limit ** 2 + 2 * 1.5 * Math.max(far - LENGTH / 2, 0)));
        if (next.cars[0] && !seen) { obstacle(far + next.cars[0].s - LENGTH, next.cars[0].speed); seen = true; }
      }
      for (const stop of next.stops ?? []) {
        const left = far + stop.distance - LENGTH / 2;
        if (left < -0.6) continue;
        const light = stop.kind === 'traffic_light' && this.light(next);
        const wait = light === 'red' || (light === 'amber' && left > car.speed ** 2 / (2 * BRAKE)) || (stop.kind === 'stop' && car.halted !== stop);
        if (wait) {
          obstacle(left + ROOM - 0.5);
          held ||= next === way;
          if (stop.kind === 'stop' && left < 1.5 && car.speed < 0.3) car.halted = stop;
        }
        if (stop.kind === 'speed_bump' && left < 8) want = Math.min(want, 20 / 3.6);
      }
      far += next.path.length;
    }
    if (onLane && route.length && end < car.speed ** 2 / (2 * BRAKE) + 4 && !leader && (held || !this.enters(car))) obstacle(end + ROOM - 1.2);
    const comfort = ROOM + Math.max(0, car.speed * SECONDS + car.speed * (car.speed - ahead) / (2 * Math.sqrt(SPEED_UP * BRAKE)));
    return Math.max(-8, SPEED_UP * (1 - (car.speed / want) ** 4 - (gap === Infinity ? 0 : (comfort / Math.max(gap, 0.1)) ** 2)));
  }

  step(seconds) {
    for (let rest = Math.min(seconds, 1); rest > 0.001; rest -= 0.1) this.tick(Math.min(rest, 0.1));
  }

  tick(dt) {
    this.time += dt;
    if (this.cars.length < this.wanted && this.doors.length) this.add(this.doors[Math.floor(this.random() * this.doors.length)], 3);
    this.patient = this.cars.filter((car) => car.waited > 15 && this.time - car.asked < 0.25 && car.way.links);
    for (const car of this.cars) car.pedal = this.push(car);
    for (const car of this.cars) {
      const before = car.speed;
      car.speed = Math.max(0, car.speed + car.pedal * dt);
      car.s += (before + car.speed) / 2 * dt;
      car.waited = car.speed < 0.3 ? car.waited + dt : 0;
      if (car.waited > car.patience && car.way.links && !car.route.some((l) => l.claims.has(car))) {  // stuck: it takes another street, or a circle of cars could wait for ever
        car.patience += 5;
        car.route = [];
        this.choose(car);
      } else if (!car.waited) car.patience = 30;
      while (car.way && car.s >= car.way.path.length) {
        const { way } = car, next = way.links ? car.route.shift() : way.to;
        way.cars.splice(way.cars.indexOf(car), 1);
        car.s -= way.path.length;
        if (!way.links) way.claims.delete(car);
        car.way = next;
        if (!next) break;
        next.cars.unshift(car);
        if (next.links) { car.halted = null; next.claims.delete(car); this.choose(car); }
      }
      if (car.way) this.show(car);
    }
    const gone = this.cars.length;
    this.cars = this.cars.filter((c) => c.way);
    this.left += gone - this.cars.length;
  }
}
