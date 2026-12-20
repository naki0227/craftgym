// Additional fall scenarios exercise actual vanilla item use at full fall height.
// The initial horizontal step off the launch is a position fixture, explicitly
// unlike the fully input-driven clutch and parkour checks.
const assert = require("node:assert/strict");
const { Vec3 } = require("vec3");

function stage(id) {
  return [192 + ((id - 1) % 8) * 64, 64 + Math.floor((id - 1) / 8) * 64];
}
const key = id => "c" + String(id).padStart(2, "0");

async function fallingPlacement(ctx, id, height, item, use, threshold) {
  const { bot, wait, delay, teleport } = ctx;
  const [x,z] = stage(id);
  const stack = bot.inventory.items().find(i => i.name === item);
  assert(stack, "Missing " + item);
  await bot.equip(stack, "hand");
  await teleport(x + 1.5, 102 + height, z + 0.5);
  await wait(() => Math.abs(bot.entity.position.x - (x+1.5)) < 0.2, 5000, 5);
  await bot.lookAt(new Vec3(x + 1.5, 101.99, z + 0.5), true);
  await wait(() => bot.entity.position.y <= threshold, 5000, 5);
  if (use === "item") {
    bot.activateItem();
  } else {
    const floor = bot.blockAt(new Vec3(x+1,101,z));
    assert(floor, "Missing landing floor");
    await bot.activateBlock(floor, new Vec3(0,1,0), new Vec3(0.5,1,0.5));
  }
  await delay(1600);
}

async function testMechanics(ctx) {
  const { bot, choose, exit, getScore, atStage, delay } = ctx;
  const results = [];
  // Separate attempts if timing crosses a tick boundary. No health or score injection.
  for (const [id,height,item,use,threshold] of [
    [2,30,"water_bucket","item",103.7],
    [3,55,"water_bucket","item",103.8],
    [13,30,"powder_snow_bucket","block",103.8],
    [17,30,"cobweb","block",103.8],
    [18,30,"slime_block","block",103.8],
    [27,20,"hay_block","block",103.8],
    [28,12,"red_bed","block",103.8],
    [22,30,"ender_pearl","item",123],
    [23,30,"wind_charge","item",105.8],
  ]) {
    if (process.env.CRAFTGYM_MECHANICS_CASES && !process.env.CRAFTGYM_MECHANICS_CASES.split(",").includes(String(id))) continue;
    const [x,z] = stage(id);
    await choose("mlg", key(id),x,z);
    let passed=false;
    for (let attempt=0; attempt<4 && !passed; attempt++) {
      const limit = threshold + 1 + [0,0.4,-0.35,0.8][attempt];
      await fallingPlacement(ctx,id,height,item,use,limit);
      const phase = await getScore("cg_phase");
      const wins = await getScore("cg_"+key(id)+"_wins");
      const hp = await getScore("cg_hp");
      console.log("MECHANICS_ATTEMPT", key(id), attempt+1, "phase",phase,"wins",wins,"hp",hp,"position",bot.entity.position);
      passed = wins > 0;
      if (!passed && attempt<3) {
        // Only retry after a resolved miss. If player is still in active state,
        // wait for the normal timeout or fail by walking off rather than inject a score.
        if (phase !== 2) {
          await ctx.teleport(x+1.5,78,z+.5);
          await delay(1200);
        }
        const retry = bot.inventory.items().find(i => i.name === "carrot_on_a_stick");
        assert(retry, "No result retry shortcut " + key(id));
        await bot.equip(retry,"hand");
        bot.activateItem();
        await atStage(x,z);
      }
    }
    results.push([key(id),passed]);
    if (await getScore("cg_phase") !== 2) {
      await ctx.teleport(x+1.5,78,z+.5);
      await delay(1200);
    }
    await exit(x,z);
  }
  console.log("MECHANICS_RESULTS", JSON.stringify(results));
  // Diagnostic mode reports per-technique failures instead of stopping early.
  // A release should not treat a failed diagnostic as a pass.
  assert(results.every(([,passed]) => passed), "Some real placements not verified");
}
module.exports = testMechanics;
