// Real vanilla server + offline localhost test player. The success scenarios
// are controlled fixtures, not human performance or full movement simulations.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { spawn } = require("node:child_process");
const mineflayer = require("mineflayer");
const { Vec3 } = require("vec3");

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
  "server-port=25568", "enable-status=false", "view-distance=3",
  "simulation-distance=3", "spawn-protection=0", "gamemode=adventure",
  "allow-flight=true", "difficulty=normal", "enforce-secure-profile=false",
  "enable-command-block=true",
].join("\n"));

const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const wait = async (predicate, timeout = 15000) => {
  const end = Date.now() + timeout;
  while (Date.now() < end) {
    if (predicate()) return;
    await delay(50);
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
async function teleport(x, y, z) {
  await command("tp SmokePlayer " + x + " " + y + " " + z, "Teleported SmokePlayer");
}
async function click(x, z, y = 102) {
  // Teleport only to the approach point, then use the physical button as a normal player.
  await teleport(x + 0.5, y - 1, z - 1.5);
  await delay(400);
  const block = bot.blockAt(new Vec3(x, y, z));
  assert(block && block.name === "stone_button", "Missing physical button: " + [x, y, z]);
  await bot.activateBlock(block);
  await delay(350);
}
async function atStage(x, z) {
  await wait(() => Math.abs(bot.entity.position.x - x) < 6 &&
    Math.abs(bot.entity.position.z - z) < 26, 25000);
  await delay(500);
  await score("cg_phase", 4);
}
async function choose(lobbyX, lobbyZ, roomX, roomZ, x, z) {
  await click(lobbyX, lobbyZ);
  await wait(() => Math.abs(bot.entity.position.z) > 60);
  await click(roomX, roomZ);
  await atStage(x, z);
}
async function exit(x, z) {
  await click(x + 22, z + 4);
  await wait(() => Math.abs(bot.entity.position.x) < 2 && Math.abs(bot.entity.position.z + 17.5) < 2);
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
async function main() {
  launch();
  await wait(() => log.includes("Done ("), 60000);
  send("gamerule sendCommandFeedback true");
  bot = mineflayer.createBot({
    host: "127.0.0.1", port: 25568, username: "SmokePlayer",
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
  // Lobby → MLG room → water drill using physical buttons only.
  await choose(-13, -8, -80, -78, 192, 64);
  await delay(600);
  await score("cg_time", 0);
  await score("cg_c01_n", 0);
  await teleport(193.5, 113, 64.5); // step off the one-block launch, no water
  await wait(() => bot.entity.position.x > 204);
  await score("cg_phase", 2);
  await score("cg_c01_n", 1);
  await score("cg_c01_wins", 0);
  await delay(1000);
  await score("cg_phase", 2); // no unsolicited retry
  await click(205, 68);
  await atStage(192, 64);
  await score("cg_time", 0);
  // Controlled bucket fixture: actual fall into a water source, not a human bucket placement.
  await command("setblock 193 101 64 minecraft:water", "Changed the block");
  await teleport(193.5, 113, 64.5);
  await wait(() => bot.entity.position.x > 204);
  await score("cg_c01_n", 2);
  await score("cg_c01_wins", 1);
  await exit(192, 64);
  // Clutch fixture: land on an orange block beside the wall.
  await choose(0, -8, -16, -78, 384, 64);
  await command("setblock 384 112 65 minecraft:orange_concrete", "Changed the block");
  await teleport(384.5, 119, 65.5);
  await wait(() => bot.entity.position.x > 396);
  await score("cg_c04_wins", 1);
  await exit(384, 64);
  // Parkour: timer waits for actual stone pressure plate, fall automatically retries.
  await choose(13, -8, 48, -78, 576, 64);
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
  await teleport(576.5, 101, 72.5);
  await wait(() => bot.entity.position.x > 588);
  await score("cg_c07_n", 2);
  await score("cg_c07_wins", 1);
  await exit(576, 64);
  bot.quit();
  bot = undefined;
  await stop();
  // Re-open the copied world and check the saved scoreboard, not the release archive.
  launch();
  await wait(() => log.includes("Done ("), 60000);
  await score("cg_c01_wins", 1);
  await score("cg_c04_wins", 1);
  await score("cg_c07_wins", 1);
  console.log("SMOKE_DONE");
}

main().catch((error) => {
  console.error("SMOKE_FAIL", error);
  process.exitCode = 1;
}).finally(async () => {
  if (bot) bot.quit();
  await stop();
});
