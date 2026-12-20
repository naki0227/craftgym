// Every actual menu button must be visible and usable from the respective spawn.
// The bot never receives navigation teleports; the map's command blocks alone move it.
const assert = require("node:assert/strict");
const { Vec3 } = require("vec3");

const faces = {
  north: [0, -1], south: [0, 1], east: [1, 0], west: [-1, 0],
};

function controls(text) {
  const lines = text.split("\n");
  return lines.flatMap((line, index) => {
    const match = line.match(/^setblock (-?\d+) (\d+) (-?\d+) minecraft:command_block.*function craftgym:([a-z0-9_/]+)"/);
    if (!match) return [];
    const next = lines[index + 1].match(/^setblock (-?\d+) (\d+) (-?\d+) minecraft:stone_button\[face=wall,facing=(\w+)\]/);
    assert(next, "Command block has no physical control: " + line);
    return [{ fn: match[4], pos: new Vec3(+next[1], +next[2], +next[3]), facing: next[4] }];
  });
}

async function press(bot, control) {
  const [dx, dz] = faces[control.facing];
  // A wall button is attached to its support at the far edge of its air cell.
  const point = control.pos.offset(0.5 - dx * 0.44, 0.5, 0.5 - dz * 0.44);
  const eye = bot.entity.position.offset(0, 1.62, 0);
  assert(eye.distanceTo(point) <= 4.5, "Out of survival reach: " + control.fn);
  await bot.lookAt(point, true);
  // Chunk packets can arrive a few ticks after a cross-world teleport.
  for (let i = 0; i < 80 && !bot.blockAt(control.pos); i++)
    await new Promise(resolve => setTimeout(resolve, 50));
  const block = bot.blockAt(control.pos);
  assert.equal(block?.name, "stone_button", "Missing button: " + control.fn);
  assert.equal(block.getProperties().facing, control.facing, "Wrong button orientation");
  const visible = bot.blockAtCursor(4.5);
  // Prismarine's collision ray excludes the thin non-colliding button; vanilla
  // selection includes it. Aim into its face, and reject intervening solids.
  const support = control.pos.offset(-dx, 0, -dz);
  assert(visible && (visible.position.equals(control.pos) || visible.position.equals(support)),
    "Button obstructed from spawn: " + control.fn + " got " + visible?.name + " at " + visible?.position);
  const supportName = bot.blockAt(support)?.name;
  assert(supportName === "command_block" ||
    (supportName === "polished_deepslate" && bot.blockAt(support.offset(0,-1,0))?.name === "command_block"),
    "Unattached or unpowered physical button");
  await bot.activateBlock(block, new Vec3(dx, 0, dz), point.minus(control.pos));
}

const nearby = (bot, control) => bot.entity.position.distanceTo(control.pos.offset(0.5, -1, 0.5)) <= 5;
const pagePattern = /^ui\/hall\/(\w+)(?:\/p\d+)?$/;

async function select(ctx, menu, family, id) {
  const { bot, wait, delay } = ctx;
  const hub = menu.find(c => c.fn === "ui/hall/" + family && nearby(bot, c));
  assert(hub, "Missing lobby control " + family);
  await press(bot, hub);
  await wait(() => Math.abs(bot.entity.position.z) > 30);
  await delay(400);
  for (let page = 0; page < 5; page++) {
    const target = menu.find(c => c.fn === id + "/select" && nearby(bot, c));
    if (target) {
      await press(bot, target);
      return;
    }
    const next = menu.find(c => pagePattern.test(c.fn) && c.fn.startsWith("ui/hall/" + family) && nearby(bot, c));
    assert(next, "No page navigation for " + family);
    const old = bot.entity.position.clone();
    await press(bot, next);
    await wait(() => bot.entity.position.distanceTo(old) > 10);
    await delay(350);
  }
  throw Error("Course not found " + id);
}

async function verifyCatalogue(ctx, menu, stageFunctions) {
  const { bot, atStage, wait, delay } = ctx;
  assert.deepEqual(stageFunctions.flatMap(([, ids]) => ids).sort(),
    menu.filter(c => c.fn.endsWith("/select")).map(c => c.fn.split("/")[0]).sort(),
    "Navigation coverage must equal the live catalogue");
  let attempts = 0;
  for (const [family, ids] of stageFunctions) {
    for (const id of ids) {
      const n = Number(id.slice(1));
      const x = 192 + ((n - 1) % 8) * 64;
      const z = 64 + Math.floor((n - 1) / 8) * 64;
      await select(ctx, menu, family, id);
      await atStage(x, z);
      // Read actual arena exit near its spawn; no teleported approach.
      const candidates = ctx.arenaControls(id).filter(c => c.fn === "game/lobby" && nearby(bot, c));
      assert.equal(candidates.length, 1, "No unambiguous local exit at " + id);
      await press(bot, candidates[0]);
      await wait(() => Math.abs(bot.entity.position.x) < 2 && Math.abs(bot.entity.position.z - 0.5) < 2);
      await delay(180);
      attempts++;
      console.log("NAVIGATION_PASS", id);
    }
  }
  console.log("CATALOGUE_NAVIGATION_PASS", attempts);
}
module.exports = { controls, press, select, verifyCatalogue };
