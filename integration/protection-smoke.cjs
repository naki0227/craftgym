// Vanilla inputs with explicit position fixtures; no injected results/health.
const assert = require("node:assert/strict");
const { Vec3 } = require("vec3");
const { simplify } = require("prismarine-nbt");
function flatten(value) {
  if (typeof value === "string") return value;
  if (Array.isArray(value)) return value.map(flatten).join("");
  if (value && typeof value === "object") return flatten(value.text) + flatten(value[""]) + flatten(value.extra);
  return "";
}
module.exports = async function testProtection(ctx) {
  const { bot, choose, teleport, score, delay, wait, atStage, exit, getScore } = ctx;
  const hud = [];
  bot._client.on("action_bar", packet => {
    const text = flatten(simplify(packet.text));
    if (text !== hud.at(-1)) {
      if (text.includes("失敗") || text.includes("成功")) console.log("HUD_TEXT", JSON.stringify(text));
      hud.push(text);
    }
  });
  async function retry(x,z) {
    const item = bot.inventory.items().find(i=>i.name==="carrot_on_a_stick");
    assert(item, "Missing retry shortcut");
    await bot.equip(item,"hand");
    bot.activateItem();
    await atStage(x,z);
  }
  await choose("mlg","c01",192,64);
  assert.equal(bot.game.gameMode,"adventure");
  assert.equal(bot.inventory.slots[42]?.name,"written_book");
  assert.equal(bot.blockAt(new Vec3(193,101,64))?.name,"gold_block");
  // Try a water bucket on quartz, outside the gold target. Player stays
  // airborne only as a fixture; the packet is ordinary item use.
  await bot.equip(bot.inventory.items().find(i=>i.name==="water_bucket"),"hand");
  await teleport(198.5,103.1,64.5);
  await bot.lookAt(new Vec3(198.5,100.99,64.5),true);
  bot.activateItem();
  await delay(700);
  assert.notEqual(bot.blockAt(new Vec3(198,101,64))?.name,"water");
  await wait(()=>hud.some(t=>/^失敗.*直近 0\/1$/.test(t)),10000);
  await score("cg_phase",2);
  assert(!bot.inventory.items().some(i=>i.name==="water_bucket"),"Result still permits placement");
  await score("cg_c01_wins",0);
  await retry(192,64);
  // Real use of the allowed gold target.
  await bot.equip(bot.inventory.items().find(i=>i.name==="water_bucket"),"hand");
  await teleport(193.5,104.8,64.5);
  await bot.lookAt(new Vec3(193.5,101.99,64.5),true);
  bot.activateItem();
  await wait(()=>bot.blockAt(new Vec3(193,102,64))?.name==="water",5000);
  await wait(()=>hud.some(t=>/^成功.*直近 1\/2$/.test(t)),10000);
  await score("cg_c01_wins",1);
  assert(!bot.inventory.items().some(i=>i.name==="water_bucket"),"Bucket remained after success");
  console.log("PROTECTED_WATER_PASS");
  await retry(192,64);
  assert.notEqual(bot.blockAt(new Vec3(193,102,64))?.name,"water");
  await teleport(193.5,114,64.5);
  await wait(()=>hud.some(t=>/^失敗.*直近 1\/3$/.test(t)),10000);
  await score("cg_phase",2);
  await score("cg_c01_n",3);
  await exit(192,64);
  // Reproduce real lava exposure, fail, retry while still burning.
  await choose("travel","c53",448,448);
  await teleport(448.5,101,428.5);
  await delay(400);
  await score("cg_phase",1);
  await teleport(448.5,100,434.5);
  await wait(()=>bot.entity.position.x>460,8000);
  await score("cg_phase",2);
  await score("cg_c53_n",1);
  ctx.send("execute store result score SmokePlayer cg_fire run data get entity SmokePlayer Fire");
  assert((await getScore("cg_fire"))>0,"Fixture did not leave player burning");
  await retry(448,448);
  assert((await getScore("cg_fire"))<=0,"Fire remained on retry");
  await delay(1100);
  assert.equal(bot.health,20,"Burning retry damaged player");
  await score("cg_phase",4);
  await teleport(448.5,101,428.5);
  await delay(900);
  await score("cg_phase",1);
  await score("cg_c53_n",1);
  console.log("LAVA_RETRY_PASS");
  // Verify result HUD was actually sent, independently of visual rendering.
  const text = hud.find(t=>/^失敗.*直近 0\/1$/.test(t));
  assert(text && text.length<35,"Missing/long result HUD: "+JSON.stringify(hud.slice(-12)));
  console.log("PROTECTION_SMOKE_DONE");
};
