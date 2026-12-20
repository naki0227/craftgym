// Normal movement and item-use regression checks for the redesigned drills.
const assert = require("node:assert/strict");
const { Vec3 } = require("vec3");

function stage(id) {
  return [192 + ((id - 1) % 8) * 64, 64 + Math.floor((id - 1) / 8) * 64];
}
function key(id) {
  return "c" + String(id).padStart(2, "0");
}
async function tick(bot) {
  await new Promise((resolve, reject) => {
    const onTick = () => { clearTimeout(timeout); resolve(); };
    const timeout = setTimeout(() => {
      bot.off("physicsTick", onTick);
      reject(new Error("No physics tick"));
    }, 3000);
    bot.once("physicsTick", onTick);
  });
}
async function clutchRun(ctx, id, gap, minimumFall, place = true) {
  const { bot, delay } = ctx;
  const [x] = stage(id);
  const ladder = id === 33;
  await bot.equip(bot.inventory.items().find(i => i.name === (ladder ? "ladder" : "orange_concrete")), "hand");
  let jumped = false, placement, peak = bot.entity.position.y;
  bot.setControlState("forward", true);
  bot.setControlState("sprint", true);
  try {
    for (let n = 0; n < 120; n++) {
      await tick(bot);
      const p = bot.entity.position;
      peak = Math.max(peak, p.y);
      if (!jumped && p.x <= x + gap + 0.12 && bot.entity.onGround) {
        bot.setControlState("jump", true);
        jumped = true;
      } else if (jumped) bot.setControlState("jump", false);
      if (place && jumped && !placement && p.x <= x + (ladder ? 1.2 : 0.8) &&
          peak - p.y >= minimumFall + 0.8) {
        const y = Math.floor(p.y - (ladder ? 2.5 : 2.3));
        const wall = bot.blockAt(new Vec3(x - 1, y, Math.floor(p.z)));
        assert.equal(wall?.name, "deepslate_tiles");
        // Real placement packet, not setblock or score injection.
        placement = bot.placeBlock(wall, new Vec3(1, 0, 0));
        placement.catch(() => {}); // awaited below after physics advances
      }
      if (jumped && bot.entity.onGround && (placement || p.y <= 101.1)) break;
      if (p.y <= 101.1 && n > 15) break;
    }
  } finally {
    bot.clearControlStates();
  }
  assert(jumped, "Did not jump from clutch launch");
  if (place) {
    assert(placement, "Did not reach the wall during descent");
    await placement;
  }
  await delay(600);
}

async function testClutches(ctx) {
  const { bot, delay, wait, command, score, teleport, choose, click, atStage, exit } = ctx;
  await choose("clutch", "c04", 384, 64);
  await clutchRun(ctx, 4, 6, 3, false);
  await score("cg_phase", 2);
  await score("cg_c04_n", 1);
  await score("cg_c04_wins", 0);
  assert(bot.entity.position.x < 396, "Failed clutch should not teleport");
  await click(391, 66, 102);
  await atStage(384, 64);

  // Pre-placed wall block is not a clutch, even if the player lands on it.
  await command("setblock 384 114 64 minecraft:orange_concrete", "Changed the block");
  await command("scoreboard players set SmokePlayer cg_blocks 1", "Set [cg_blocks]");
  await teleport(384.5, 121, 64.5);
  await wait(() => Math.abs(bot.entity.position.y - 115) < 0.15);
  await score("cg_phase", 2);
  await score("cg_airplaced", 0);
  await score("cg_c04_wins", 0);
  await score("cg_c04_n", 2);
  await click(391, 66, 102);
  await atStage(384, 64);
  await command("execute if block 384 114 64 minecraft:air run say CLUTCH_RESET_OK", "CLUTCH_RESET_OK");
  await clutchRun(ctx, 4, 6, 3);
  await score("cg_c04_wins", 1);
  await score("cg_airplaced", 1);
  await score("cg_c04_n", 3);
  assert(bot.entity.position.y > 103, "No elevated clutch landing");
  assert(bot.entity.position.x < 385, "Clutch success moved the player");

  // Ending success must leave gravity/controls alone.
  await bot.lookAt(new Vec3(390, bot.entity.position.y + 1.62, 64.5), true);
  bot.setControlState("forward", true);
  try { await wait(() => bot.entity.position.y < 101.1, 8000); }
  finally { bot.clearControlStates(); }
  await delay(300);
  await score("cg_phase", 2);
  await score("cg_c04_wins", 1);
  await exit(384, 64);

  for (const [id, gap, minFall] of [[5,7,4],[6,8,5],[33,7,4]]) {
    const [x,z] = stage(id);
    await choose("clutch", key(id), x, z);
    await clutchRun(ctx, id, gap, minFall);
    await score("cg_airplaced", 1);
    await score("cg_" + key(id) + "_n", 1);
    await score("cg_" + key(id) + "_wins", 1);
    await exit(x,z);
  }
}

async function bridgeRun(ctx, id, mode) {
  const { bot, delay, wait, choose, score, exit } = ctx;
  const [x,z] = stage(id);
  await choose("bridge", key(id), x, z);
  await bot.equip(bot.inventory.items().find(i => i.name === "white_concrete"), "hand");
  await bot.lookAt(new Vec3(x + 0.5, 102.62, z + 10), true);
  bot.setControlState("forward", true);
  try {
    await wait(() => bot.entity.position.z >= z - 18.7, 8000, 10);
    bot.setControlState("forward", false);
    await bot.lookAt(new Vec3(x + 0.5, 101, z - 30), true);
    for (let i = 0; i < 12; i++) {
      const last = z - 18 + i;
      bot.setControlState("sneak", mode === "full");
      bot.setControlState("back", true);
      await wait(() => bot.entity.position.z >= last + 0.65, 8000, 5);
      if (mode === "half") bot.setControlState("sneak", true);
      await wait(() => bot.entity.position.z >= last + 1.03, 8000, 5);
      bot.setControlState("back", false);
      const block = bot.blockAt(new Vec3(x, 100, last));
      await bot.placeBlock(block, new Vec3(0, 0, 1));
      await delay(100);
      if (mode === "half") { bot.setControlState("sneak", false); await delay(100); }
    }
    bot.setControlState("back", true);
    await wait(() => bot.entity.position.x > x + 12 || bot.entity.position.z >= z - 2, 8000, 10);
  } finally {
    bot.clearControlStates();
  }
  await delay(500);
  await score("cg_placed", 12);
  await score("cg_phase", 2);
  if (mode === "none") await score("cg_shift_ticks", 0);
  if (mode === "full") await score("cg_free_ticks", 0);
  if (mode === "half") await score("cg_shift_cycles", 12);
  await exit(x,z);
}

async function testBridges(ctx) {
  for (const [id, mode] of [[10,"full"],[11,"half"],[12,"none"]]) {
    await bridgeRun(ctx, id, mode);
    await ctx.score("cg_" + key(id) + "_wins", 1);
  }
  // The same real bridge with crouch input must NOT pass a no-shift drill.
  await bridgeRun(ctx, 12, "full");
  await ctx.score("cg_c12_n", 2);
  await ctx.score("cg_c12_wins", 1);
}

async function testIce(ctx) {
  const { bot, choose, score, exit } = ctx;
  const [x,z] = stage(50);
  await choose("parkour", "c50", x, z);
  const edges = [z-11,z-6,z-1,z+4], targets = [x+.5,x+1.5,x+.5,x+.5];
  let next = 0, lastJump = -10;
  bot.setControlState("sprint", true);
  bot.setControlState("forward", true);
  try {
    for (let n = 0; n < 160; n++) {
      await tick(bot);
      const p = bot.entity.position;
      if (p.x > x + 12) break;
      assert(p.y >= 96 && !(n > 20 && p.z < z - 20), "Fell from ice precisions");
      const target = targets[Math.max(0,next-1)];
      const lookx = p.x + Math.max(-1.5,Math.min(1.5,(target-p.x)*1.8));
      await bot.lookAt(new Vec3(lookx,p.y+1.62,p.z+4),true);
      const edge = edges[next];
      if (p.z >= edge-.08 && p.z <= edge+.299 && bot.entity.onGround && n-lastJump>2) {
        bot.setControlState("jump",true);
        lastJump=n;
        next++;
        await bot.lookAt(new Vec3(targets[next-1],p.y+1.62,p.z+4),true);
      } else if (n>lastJump) bot.setControlState("jump",false);
    }
  } finally { bot.clearControlStates(); }
  assert.equal(next, 4);
  await score("cg_c50_wins", 1);
  await exit(x,z);
}

async function testPearl(ctx) {
  const { bot, choose, send, delay, wait, score, getScore, exit } = ctx;
  const [x,z] = stage(58);
  const targets = [[0,-7,100],[-6,-1,100],[6,10,100],[0,17,104],[-7,13,96],[7,3,106]];
  const visible = () => targets.map(([dx,dz,y], i) =>
    bot.blockAt(new Vec3(x+dx,y,z+dz))?.name === "emerald_block" ? i : -1).filter(i => i >= 0);
  // Vanilla pearls have random spread. Test real attempts rather than
  // requiring a single stochastic throw to succeed on every CI host.
  for (let attempt = 1; attempt <= 5; attempt++) {
    await choose("travel", "c58", x,z);
    let prior = -1, cur = -1;
    for (let i = 0; i < (attempt === 1 ? 7 : 1) || (cur !== 0 && i < 60); i++) {
      if (i) { send("execute as SmokePlayer at @s run function craftgym:c58/start"); }
      // Wait for the server's new variant and for the client chunk update.
      // A fixed sleep can observe an old target under server load.
      const variant = await getScore("cg_variant");
      await wait(() => {
        const active = visible();
        return active.length === 1 && active[0] === variant - 1;
      }, 8000);
      cur=variant-1;
      assert.notEqual(cur,prior,"Target should change after retry");
      prior=cur;
    }
    assert.equal(cur,0,"Short target not selected");
    await bot.lookAt(new Vec3(x+.5,102.62,z+5),true);
    bot.setControlState("forward",true);
    try { await wait(()=>bot.entity.position.z>=z-19.7,8000,5); }
    finally { bot.clearControlStates(); }
    await delay(250);
    await score("cg_phase",1);
    await bot.equip(bot.inventory.items().find(i=>i.name==="ender_pearl"),"hand");
    // Aim slightly higher than the destination to compensate for gravity.
    await bot.lookAt(new Vec3(x+.5,102.2,z-6.5),true);
    bot.activateItem();
    await wait(() => bot.entity.position.x > x + 12, 8000);
    await score("cg_c58_n",attempt);
    const wins = await getScore("cg_c58_wins");
    await exit(x,z);
    if (wins === 1) return;
  }
  throw new Error("Pearl missed on all five real attempts");
}

module.exports = { testClutches, testBridges, testIce, testPearl };
