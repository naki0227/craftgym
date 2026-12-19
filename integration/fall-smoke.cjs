// Fall-family end-to-end scenarios; actual interactions plus explicitly marked fixtures.
const assert = require("node:assert/strict");
const { Vec3 } = require("vec3");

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
  await choose(-13, -8, -80, -78, 192, 64);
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
  await click(197, 69); // nearby ground-level retry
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
  await click(197, 69);
  await atStage(192, 64);
  await command("setblock 193 101 64 minecraft:water", "Changed the block");
  await teleport(193.5, 113, 64.5);
  await wait(() => bot.entity.position.y < 102.1);
  await delay(400);
  await score("cg_c01_n", 3);
  await score("cg_c01_wins", 2);
  await exit(192, 64);
  // Boat MLG: use the real boat item and a second vanilla entity interaction.
  // A near-ground position fixture enables reproducible placement and mounting
  // without pretending a bot's timing is equivalent to a human's 30-block MLG.
  await choose(-13, -8, -48, -78, 512, 128);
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
  await choose(-13, -8, -48, -54, 448, 640);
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
  // A bare-wall miss must allow landing at ground level and manual retry.
  await choose(0, -8, -16, -78, 384, 64);
  await teleport(384.5, 113, 65.5);
  await wait(() => bot.entity.position.y < 101.1);
  await delay(300);
  await score("cg_phase", 2);
  await score("cg_c04_n", 1);
  await score("cg_c04_wins", 0);
  assert(bot.entity.position.x < 392, "Clutch miss unexpectedly teleported");
  await click(389, 69);
  await atStage(384, 64);
  // A block not attached to the actual wall must not count as a wall clutch.
  await command("setblock 387 106 65 minecraft:orange_concrete", "Changed the block");
  await command("scoreboard players set SmokePlayer cg_blocks 1", "Set [cg_blocks]");
  await teleport(387.5, 113, 65.5);
  await wait(() => Math.abs(bot.entity.position.y - 107) < 0.15);
  await delay(500);
  await score("cg_phase", 1);
  await score("cg_c04_n", 1);
  await teleport(388.5, 107, 65.5); // step off the unattached fixture
  await wait(() => bot.entity.position.y < 101.1);
  await delay(300);
  await score("cg_c04_n", 2);
  await score("cg_c04_wins", 0);
  await click(389, 69);
  await atStage(384, 64);
  // Controlled placement + usage-score fixture; the fall and ground contact are real.
  await command("setblock 384 106 65 minecraft:orange_concrete", "Changed the block");
  await command("scoreboard players set SmokePlayer cg_blocks 1", "Set [cg_blocks]");
  await teleport(384.5, 113, 65.5);
  await wait(() => Math.abs(bot.entity.position.y - 107) < 0.15);
  await delay(500);
  await score("cg_phase", 2);
  await score("cg_c04_n", 3);
  await score("cg_c04_wins", 1);
  assert(Math.abs(bot.entity.position.y - 107) < 0.15, "Clutch success must stay on the block");
  assert(Math.abs(bot.entity.position.x - 384.5) < 0.4, "Clutch success unexpectedly teleported");
  // Walk off naturally, then observe the original result and descend under gravity.
  await bot.lookAt(new Vec3(390, bot.entity.position.y + 1.62, 65.5), true);
  bot.setControlState("forward", true);
  try {
    await wait(() => bot.entity.position.y < 101.1, 8000);
  } finally {
    bot.setControlState("forward", false);
  }
  await delay(300);
  await score("cg_phase", 2);
  await score("cg_c04_n", 3);
  await score("cg_c04_wins", 1);
  assert(bot.entity.position.x < 395, "Ground return was not natural");
  await click(389, 69);
  await atStage(384, 64);
  await command("execute if block 384 106 65 minecraft:air run say CLUTCH_RESET_OK", "CLUTCH_RESET_OK");
  const clutchExit = bot.blockAt(new Vec3(381, 114, 64));
  assert(clutchExit && clutchExit.name === "stone_button");
  await bot.activateBlock(clutchExit);
  await wait(() => Math.abs(bot.entity.position.x) < 2);
  await score("cg_phase", 0);
};
