// Fall-family end-to-end scenarios; actual interactions plus explicitly marked fixtures.
const assert = require("node:assert/strict");
const { Vec3 } = require("vec3");
const { press } = require("./navigation-smoke.cjs");

module.exports = async function testFall({ bot, delay, wait, command, score, teleport, choose, click, atStage, exit }) {
  async function dismountBoat(boat) {
    // Mineflayer 1.21.1 does not clear its cached vehicle on an empty
    // set_passengers packet. Observe the actual server packet, then repair only
    // the test client's cache (never the game's state).
    let dismounted = false;
    const syncDismount = packet => {
      if (packet.entityId === boat.id && !packet.passengers.includes(bot.entity.id)) {
        dismounted = true;
        bot.vehicle = null;
        bot.entity.vehicle = null;
        boat.passengers = [];
      }
    };
    bot._client.on("set_passengers", syncDismount);
    try {
      bot.dismount();
      try {
        await wait(() => dismounted, 2500);
      } catch {
        // Use the server fixture if this version of the test bot cannot dismount.
        await command("ride SmokePlayer dismount", "stopped riding");
        await wait(() => dismounted, 5000);
      }
    } finally {
      bot._client.removeListener("set_passengers", syncDismount);
    }
  }
  // Lobby → MLG room → water drill using physical buttons only.
  await choose("mlg", "c01", 192, 64);
  await delay(600);
  await score("cg_time", 0);
  await score("cg_c01_n", 0);
  await teleport(193.5, 113, 64.5); // step off the one-block launch, no water
  await wait(() => bot.entity.position.y < 101.1);
  await delay(300);
  await score("cg_phase", 2);
  await score("cg_c01_n", 1);
  await score("cg_c01_wins", 0);
  await delay(1000);
  assert(bot.entity.position.x < 200, "MLG miss unexpectedly teleported");
  await score("cg_phase", 2); // no unsolicited retry
  // The failed attempt must leave survival/item use intact. A late bucket may
  // create real water as normal, but it must not rewrite the already-recorded miss.
  assert.equal(bot.game.gameMode, "survival");
  const bucket = bot.inventory.items().find(item => item.name === "water_bucket");
  assert(bucket, "Water bucket disappeared on failure");
  await bot.equip(bucket, "hand");
  await bot.lookAt(new Vec3(194.5, 100.99, 64.5), true);
  bot.activateItem();
  await wait(() => bot.blockAt(new Vec3(194, 101, 64))?.name === "water", 5000);
  await score("cg_c01_wins", 0);
  await score("cg_c01_n", 1);
  // The optional right-click shortcut must work without moving or teleporting.
  await bot.equip(bot.inventory.items().find(i => i.name === "carrot_on_a_stick"), "hand");
  bot.activateItem();
  await atStage(192, 64);
  await score("cg_time", 0);
  // Actual water bucket use in vanilla, not a server setblock. The position
  // fixture places the falling player inside ordinary interaction range so this
  // test is deterministic across hosts; it does not certify human last-tick timing.
  await bot.equip(bot.inventory.items().find(item => item.name === "water_bucket"), "hand");
  await teleport(193.5, 103.6, 64.5);
  await wait(() => Math.abs(bot.entity.position.x - 193.5) < 0.3);
  await bot.lookAt(new Vec3(193.5, 100.99, 64.5), true);
  bot.activateItem();
  await wait(() => bot.blockAt(new Vec3(193, 101, 64))?.name === "water", 5000);
  await wait(() => bot.entity.position.y < 102.1);
  await delay(400);
  await score("cg_c01_n", 2);
  await score("cg_c01_wins", 1);
  assert.equal(bot.game.gameMode, "survival");
  assert(bot.entity.position.x < 200, "MLG success unexpectedly teleported");
  await press(bot, {fn:"game/retry", facing:"north", pos:new Vec3(195,102,66)});
  await atStage(192, 64);
  await command("setblock 193 101 64 minecraft:water", "Changed the block");
  await teleport(193.5, 113, 64.5);
  await wait(() => bot.entity.position.y < 102.1);
  await delay(400);
  await score("cg_c01_n", 3);
  await score("cg_c01_wins", 1);
  await exit(192, 64);
  // Boat MLG: use the real boat item and a second vanilla entity interaction.
  // A near-ground position fixture enables reproducible placement and mounting
  // without pretending a bot's timing is equivalent to a human's 30-block MLG.
  await choose("mlg", "c14", 512, 128);
  await bot.equip(bot.inventory.items().find(item => item.name === "oak_boat"), "hand");
  await teleport(513.5, 103.6, 128.5);
  await wait(() => Math.abs(bot.entity.position.x - 513.5) < 0.3);
  await bot.lookAt(new Vec3(513.5, 100.99, 128.5), true);
  bot.activateItem();
  const nearbyBoat = () => bot.nearestEntity(entity => entity.name === "boat" &&
    entity.position.distanceTo(bot.entity.position) < 5);
  await wait(() => Boolean(nearbyBoat()), 5000);
  const boat = nearbyBoat();
  assert(boat);
  await score("cg_c14_wins", 0); // placement alone is not a success
  await bot.activateEntity(boat);
  await wait(() => bot.vehicle?.id === boat.id, 5000);
  await delay(400);
  await score("cg_phase", 2);
  await score("cg_c14_n", 1);
  await score("cg_c14_wins", 1);
  assert(bot.vehicle?.id === boat.id, "Boat mount was interrupted on success");
  assert.equal(bot.game.gameMode, "survival");
  await dismountBoat(boat);
  await delay(400);
  await command("execute if entity @e[type=minecraft:boat,x=508,y=98,z=124,dx=10,dy=10,dz=10] run say BOAT_PRESENT", "BOAT_PRESENT");
  await score("cg_c14_n", 1);
  await exit(512, 128);
  // Beginner boat: real eight-block fall and two normal interactions. Only
  // horizontal movement off the cyan launch is a fixture; damage is vanilla.
  await choose("mlg", "c77", 448, 640);
  await bot.equip(bot.inventory.items().find(item => item.name === "oak_boat"), "hand");
  await teleport(449.5, 109, 640.5);
  await wait(() => Math.abs(bot.entity.position.x - 449.5) < 0.3, 5000, 5);
  await bot.lookAt(new Vec3(449.5, 100.99, 640.5), true);
  await wait(() => bot.entity.position.y <= 103.79, 5000, 5);
  bot.activateItem();
  await wait(() => Boolean(nearbyBoat()), 5000, 5);
  const lowBoat = nearbyBoat();
  assert(lowBoat);
  bot.mount(lowBoat);
  await wait(() => bot.vehicle?.id === lowBoat.id, 5000, 5);
  await delay(800);
  await score("cg_phase", 2);
  await score("cg_c77_n", 1);
  await score("cg_c77_wins", 1);
  assert.equal(bot.health, 20, "Full beginner boat landing took damage");
  assert(bot.vehicle?.id === lowBoat.id);
  await dismountBoat(lowBoat);
  await exit(448, 640);
};
