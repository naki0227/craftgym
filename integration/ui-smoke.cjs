// Verify the client receives short actionbar feedback and the physical/held-item UI
// works. This validates the network text and redstone, not rendered font pixels.
const assert = require("node:assert/strict");
const { Vec3 } = require("vec3");
const { simplify } = require("prismarine-nbt");
const { press } = require("./navigation-smoke.cjs");

function flatten(value) {
  if (typeof value === "string") return value;
  if (Array.isArray(value)) return value.map(flatten).join("");
  if (value && typeof value === "object") return flatten(value.text) + flatten(value[""]) + flatten(value.extra);
  return "";
}

module.exports = async function testUI(ctx) {
  const { bot, choose, wait, delay, score, teleport, atStage, exit } = ctx;
  const hud = [];
  bot._client.on("action_bar", packet => hud.push(flatten(simplify(packet.text))));
  await choose("mlg","c01",192,64);
  await wait(() => hud.some(t => t.includes("準備完了")));
  await teleport(193.5,114,64.5);
  await wait(() => hud.some(t => /^失敗.*直近 0\/1$/.test(t)));
  await score("cg_phase",2);
  const result = hud.find(t => /^失敗.*直近 0\/1$/.test(t));
  assert(result.length < 35, "Overflowing result HUD: " + result);
  console.log("HUD_PASS",result);
  // Retry button is now supported by a real stone pedestal and buried command.
  await teleport(197.5,101,66.5);
  await wait(()=>Math.abs(bot.entity.position.x-197.5)<.2 && Math.abs(bot.entity.position.z-66.5)<.2);
  await delay(350);
  const retryControl={fn:"game/retry",facing:"north",pos:new Vec3(199,102,66)};
  await press(bot,retryControl);
  try { await wait(()=>bot.entity.position.y>113.5,2500); }
  catch { await delay(1100); await press(bot,retryControl); await wait(()=>bot.entity.position.y>113.5,5000); }
  await atStage(192,64);
  await teleport(193.5,114,64.5);
  await delay(1800);
  await score("cg_c01_n",2);
  await bot.equip(bot.inventory.items().find(i=>i.name==="carrot_on_a_stick"),"hand");
  bot.activateItem();
  await atStage(192,64);
  await teleport(193.5,114,64.5);
  await delay(1800);
  await score("cg_c01_n",3);
  await exit(192,64);
  // Automatic parkour fail must be visible for a moment without delaying readiness.
  await choose("parkour","c07",576,64);
  await teleport(576.5,101,44.5);
  await delay(300);
  await score("cg_phase",1);
  const before = hud.length;
  await teleport(576.5,88,54.5);
  await wait(() => hud.slice(before).some(t => /^失敗.*直近 0\/1$/.test(t)));
  await atStage(576,64);
  await wait(()=>hud.slice(before).some(t=>t.includes("感圧板で開始")),5000);
  console.log("AUTO_RETRY_HUD_PASS");
  await teleport(576.5,101,44.5);
  await delay(300);
  await teleport(576.5,101,70.5);
  await wait(()=>Math.abs(bot.entity.position.x-593.5)<.3 && Math.abs(bot.entity.position.z-60.5)<.3);
  await delay(350);
  await score("cg_phase",2);
  const messages=[];
  bot.on("messagestr", message=>messages.push(message));
  await press(bot,{fn:"game/stats",facing:"north",pos:new Vec3(596,101,63)});
  await wait(()=>messages.some(message=>message.includes("成功数:")));
  console.log("STATS_BUTTON_PASS");
  await exit(576,64);
  console.log("UI_SMOKE_DONE");
};
