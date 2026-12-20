// Real vanilla server + offline localhost test player. The success scenarios
// include controlled fixtures and a normal-input head-hitter traversal, not human play.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { spawn } = require("node:child_process");
const mineflayer = require("mineflayer");
const { Vec3 } = require("vec3");
const testFall = require("./fall-smoke.cjs");
const testProtection = require("./protection-smoke.cjs");
const testUI = require("./ui-smoke.cjs");
const testMechanics = require("./mechanics-smoke.cjs");
const testRoutes = require("./route-smoke.cjs");
const { controls, press, select, verifyCatalogue } = require("./navigation-smoke.cjs");
const { testClutches, testBridges, testIce, testPearl } = require("./training-smoke.cjs");

const [jarArg, worldArg, workArg, acceptance] = process.argv.slice(2);
assert(jarArg && worldArg && workArg && acceptance === "--accept-eula",
  "Usage: node integration/smoke.cjs <official jar> <world folder> <new work folder> --accept-eula");
const jar = path.resolve(jarArg);
const world = path.resolve(worldArg);
const work = path.resolve(workArg);
assert(!fs.existsSync(work), "Use a new test work folder");
fs.mkdirSync(work, { recursive: true });
fs.cpSync(world, path.join(work, "CraftGym"), { recursive: true });
fs.writeFileSync(path.join(work, "eula.txt"), "eula=true\n");
fs.writeFileSync(path.join(work, "server.properties"), [
  "level-name=CraftGym", "online-mode=false", "server-ip=127.0.0.1",
  "server-port=" + (process.env.CRAFTGYM_TEST_PORT || "25568"), "enable-status=false", "view-distance=3",
  "simulation-distance=3", "spawn-protection=0", "gamemode=adventure",
  "allow-flight=true", "difficulty=normal", "enforce-secure-profile=false",
  "enable-command-block=true",
].join("\n"));

const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const wait = async (predicate, timeout = 15000, pollMs = 50) => {
  const end = Date.now() + timeout;
  while (Date.now() < end) {
    if (predicate()) return;
    await delay(pollMs);
  }
  throw new Error("Timeout waiting for server/player");
};
let server;
let log = "";
let bot;
function launch() {
  log = "";
  server = spawn("java", ["-Xmx1100M", "-Xms256M", "-jar", jar, "nogui"], {
    cwd: work, stdio: ["pipe", "pipe", "pipe"],
  });
  server.stdout.on("data", (data) => {
    log += data.toString();
    process.stdout.write(data);
  });
  server.stderr.on("data", (data) => process.stderr.write(data));
}
function send(command) {
  server.stdin.write(command + "\n");
}
async function command(commandText, expected) {
  const offset = log.length;
  send(commandText);
  await wait(() => log.slice(offset).includes(expected));
}
async function score(name, value) {
  await command("scoreboard players get SmokePlayer " + name, "has " + value + " [" + name + "]");
  console.log("PASS", name, value);
}
async function getScore(name) {
  const offset = log.length;
  send("scoreboard players get SmokePlayer " + name);
  const pattern = new RegExp("SmokePlayer has (-?\\d+) \\[" + name + "\\]");
  await wait(() => pattern.test(log.slice(offset)));
  return Number(log.slice(offset).match(pattern)[1]);
}
async function teleport(x, y, z) {
  await command("tp SmokePlayer " + x + " " + y + " " + z, "Teleported SmokePlayer");
}
async function click(x, z, y = 102) {
  // Teleport only to the approach point, then use the physical button as a normal player.
  await teleport(x + 0.5, Math.max(101, y - 1), z - 1.5);
  await delay(400);
  const block = bot.blockAt(new Vec3(x, y, z));
  assert(block && block.name === "stone_button", "Missing physical button: " + [x, y, z]);
  await bot.activateBlock(block);
  await delay(350);
}
async function atStage(x, z) {
  await wait(() => Math.abs(bot.entity.position.x - x) < 12 &&
    Math.abs(bot.entity.position.z - z) < 26, 25000);
  await delay(500);
  await score("cg_phase", 4);
}
const installedMenu = fs.readFileSync(path.join(world, "datapacks/craftgym/data/craftgym/function/build/install.mcfunction"), "utf8");
const menu = controls(installedMenu);
function arenaControls(id) {
  return controls(fs.readFileSync(path.join(world, "datapacks/craftgym/data/craftgym/function", id, "build.mcfunction"), "utf8"));
}
async function choose(family, id, x, z) {
  await select({bot, wait, delay}, menu, family, id);
  await atStage(x, z);
}
async function exit(x, z) {
  const item = bot.inventory.items().find(i => i.name === "warped_fungus_on_a_stick");
  if (item) {
    // Actual hotbar right-click from the landing position.
    await bot.equip(item, "hand");
    bot.activateItem();
  } else {
    await press(bot, {fn:"game/lobby", facing:"east", pos:new Vec3(x + 14, 101, z - 3)});
  }
  await wait(() => Math.abs(bot.entity.position.x) < 2 && Math.abs(bot.entity.position.z - 0.5) < 2);
  await score("cg_phase", 0);
}
async function stop() {
  if (!server || server.exitCode !== null) return;
  const exit = new Promise((resolve) => server.once("exit", resolve));
  send("stop");
  const timeout = setTimeout(() => server.kill(), 30000);
  await exit;
  clearTimeout(timeout);
}
async function testHeadHitter() {
  await bot.lookAt(new Vec3(384.5, 102.62, 410), true);
  const edges = [368, 372, 376, 380, 384, 388];
  let next = 0;
  let lastJump = -10;
  bot.setControlState("forward", true);
  bot.setControlState("sprint", true);
  try {
    for (let tick = 1; tick <= 130; tick++) {
      await new Promise((resolve, reject) => {
        const onTick = () => {
          clearTimeout(timeout);
          resolve();
        };
        const timeout = setTimeout(() => {
          bot.off("physicsTick", onTick);
          reject(new Error("No physics tick during head-hitter"));
        }, 3000);
        bot.once("physicsTick", onTick);
      });
      const p = bot.entity.position;
      if (p.x > 396) break;
      assert(p.y >= 96 && !(tick > 15 && p.z < 362), "Fell from head-hitter");
      const edge = edges[next];
      const lower = next === 0 ? edge : edge - 0.015;
      if (p.z >= lower && p.z <= edge + 0.299 && bot.entity.onGround && tick - lastJump > 2) {
        bot.setControlState("jump", true);
        lastJump = tick;
        next++;
      } else if (tick > lastJump) {
        bot.setControlState("jump", false);
      }
    }
  } finally {
    bot.clearControlStates();
  }
  assert.equal(next, edges.length, "Did not jump across all six gaps");
  await wait(() => bot.entity.position.x > 396, 3000);
}

async function main() {
  launch();
  await wait(() => log.includes("Done ("), 60000);
  send("gamerule sendCommandFeedback true");
  bot = mineflayer.createBot({
    host: "127.0.0.1", port: Number(process.env.CRAFTGYM_TEST_PORT || "25568"), username: "SmokePlayer",
    auth: "offline", version: "1.21.1",
  });
  bot.on("error", (error) => console.error("BOT", error.message));
  await new Promise((resolve, reject) => {
    bot.once("spawn", resolve);
    bot.once("kicked", reject);
    setTimeout(() => reject(new Error("Spawn timeout")), 25000).unref();
  });
  await delay(750);
  await score("cg_phase", 0);
  const ctx = { bot, delay, wait, command, score, teleport, choose, click, atStage, exit, send, getScore, arenaControls };
  if (process.env.CRAFTGYM_PROTECTION_ONLY === "1") { await testProtection(ctx); return; }
  if (process.env.CRAFTGYM_UI_ONLY === "1") { await testUI(ctx); return; }
  if (process.env.CRAFTGYM_NAV_ONLY === "1") {
    await verifyCatalogue(ctx, menu, [
      ["mlg", ["c01","c02","c03","c13","c77","c14","c16","c17","c18","c22","c23","c24","c25","c27","c28"]],
      ["clutch", ["c04","c05","c06","c33"]],
      ["parkour", ["c07","c08","c09","c38","c39","c41","c42","c43","c44","c45","c50","c51","c78","c79"]],
      ["travel", ["c53","c54","c55","c58","c76","c59","c60","c62","c63"]],
      ["bridge", ["c10","c11","c12","c68","c69"]],
      ["rta", ["c72","c73","c74"]],
    ]);
    return;
  }
  if (process.env.CRAFTGYM_MECHANICS_ONLY === "1") { await testMechanics(ctx); return; }
  if (process.env.CRAFTGYM_ROUTES_ONLY === "1") { await testRoutes(ctx); return; }
  await testFall(ctx);
  await testClutches(ctx);
  // Parkour: timer waits for actual stone pressure plate, fall automatically retries.
  await choose("parkour", "c07", 576, 64);
  await score("cg_time", 0);
  await teleport(576.5, 101, 44.5);
  await delay(400);
  await score("cg_phase", 1);
  await teleport(576.5, 88, 54.5);
  await wait(() => bot.entity.position.y > 100 && bot.entity.position.z < 43);
  await score("cg_phase", 4);
  await score("cg_time", 0);
  await score("cg_c07_n", 1);
  await teleport(576.5, 101, 44.5);
  await delay(400);
  await teleport(576.5, 101, 70.5);
  await wait(() => bot.entity.position.x > 588);
  await score("cg_c07_n", 2);
  await score("cg_c07_wins", 1);
  await exit(576, 64);
  // Head-hitter: traverse all six gaps using sprint/jump inputs without course teleports.
  await choose("parkour", "c44", 384, 384);
  await testHeadHitter();
  await score("cg_c44_n", 1);
  await score("cg_c44_wins", 1);
  await exit(384, 384);
  await testIce(ctx);
  await testBridges(ctx);
  await testPearl(ctx);
  bot.quit();
  bot = undefined;
  await stop();
  // Re-open the copied world and check the saved scoreboard, not the release archive.
  launch();
  await wait(() => log.includes("Done ("), 60000);
  await score("cg_c01_wins", 1);
  await score("cg_c04_wins", 1);
  await score("cg_c14_wins", 1);
  await score("cg_c77_wins", 1);
  await score("cg_c07_wins", 1);
  await score("cg_c44_wins", 1);
  for (const id of ["c05","c06","c33","c10","c11","c12","c50","c58"]) await score("cg_" + id + "_wins", 1);
  console.log("SMOKE_DONE");
}

main().catch((error) => {
  console.error("SMOKE_FAIL", error);
  process.exitCode = 1;
}).finally(async () => {
  if (bot) bot.quit();
  await stop();
});
