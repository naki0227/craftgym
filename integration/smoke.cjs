// Real vanilla server + offline localhost test player. The success scenarios
// are controlled fixtures, not human performance or full movement simulations.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { spawn } = require("node:child_process");
const mineflayer = require("mineflayer");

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
  "allow-flight=true", "difficulty=peaceful", "enforce-secure-profile=false",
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
async function choose(id, x, z) {
  bot.chat("/trigger cg_pick set " + id);
  await wait(() => Math.abs(bot.entity.position.x - x) < 7 &&
    Math.abs(bot.entity.position.z - z) < 19, 20000);
  console.log("PASS choose", id, bot.entity.position);
  await delay(400);
}
async function exit() {
  bot.chat("/trigger cg_exit");
  await wait(() => Math.abs(bot.entity.position.x) < 2 && Math.abs(bot.entity.position.z) < 2);
  await delay(250);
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
  await choose(1, -48, 48);
  await wait(() => bot.entity.position.y < 103);
  await delay(300);
  await score("cg_c01_n", 1);
  await score("cg_c01_wins", 0);
  await wait(() => bot.entity.position.y > 108);
  console.log("PASS automatic retry");
  // Bucket fixture: place water in the landing cell before the real falling player reaches it.
  send("setblock -48 101 48 minecraft:water");
  await wait(() => bot.entity.position.y < 103);
  await delay(350);
  await score("cg_c01_wins", 1);
  await exit();
  // Clutch fixture: a block placed at the wall and a real player landing on it.
  await choose(4, -48, 96);
  send("setblock -48 95 96 minecraft:orange_concrete");
  await teleport(-47.5, 96.01, 96.5);
  await delay(800);
  await exit();
  await score("cg_c04_wins", 1);
  // Finish fixtures test success recognition; they do not simulate jumps or bridge placement.
  await choose(7, -48, 144);
  await teleport(-47.5, 101, 145.5);
  await delay(500);
  await exit();
  await score("cg_c07_wins", 1);
  await choose(10, -48, 192);
  await teleport(-47.5, 101, 194.5);
  await delay(500);
  await exit();
  await score("cg_c10_wins", 1);
  bot.quit();
  bot = undefined;
  await stop();
  // Re-open the copied world and check the saved scoreboard, not the release archive.
  launch();
  await wait(() => log.includes("Done ("), 60000);
  await score("cg_c01_wins", 1);
  await score("cg_c04_wins", 1);
  await score("cg_c07_wins", 1);
  await score("cg_c10_wins", 1);
  console.log("SMOKE_DONE");
}

main().catch((error) => {
  console.error("SMOKE_FAIL", error);
  process.exitCode = 1;
}).finally(async () => {
  if (bot) bot.quit();
  await stop();
});
