// Physical movement checks for the mixed and isolated parkour courses.
// No command teleports after the course is selected.
const assert = require("node:assert/strict");
const { Vec3 } = require("vec3");
const { once } = require("node:events");
const stage = id => [192 + ((id - 1) % 8) * 64, 64 + Math.floor((id - 1) / 8) * 64];
const key = id => "c" + String(id).padStart(2,"0");

async function runJumps(ctx, id, offsets, deltas) {
  const { bot, choose, getScore, exit } = ctx;
  const [x,z] = stage(id);
  await choose("parkour", key(id),x,z);
  const edges = offsets.map(d=>z+d);
  let next=0, lastJump=-10;
  bot.setControlState("sprint",true);
  bot.setControlState("forward",true);
  try {
    for (let n=0; n<190; n++) {
      await once(bot,"physicsTick");
      const p=bot.entity.position;
      if (p.x>x+12) break;
      if (p.y<95 || (n>25 && p.z<z-20)) break;
      const edge=edges[next];
      const target=x+.5+deltas[Math.max(0,next-1)];
      await bot.lookAt(new Vec3(p.x+Math.max(-3,Math.min(3,(target-p.x)*3)),p.y+1.62,p.z+4),true);
      if (p.z>=edge-.18 && p.z<=edge+.299 && bot.entity.onGround && n-lastJump>2) {
        await bot.lookAt(new Vec3(x+.5+deltas[next],p.y+1.62,p.z+4),true);
        bot.setControlState("jump",true);
        lastJump=n;
        next++;
      } else if(n>lastJump) bot.setControlState("jump",false);
    }
  } finally {
    bot.clearControlStates();
  }
  const wins=await getScore("cg_"+key(id)+"_wins");
  console.log("ROUTE_RESULT",key(id), "wins",wins,"jumps",next,"position",bot.entity.position);
  if (wins===0) {
    // Parkour automatically returns to the start on a miss. Exit using start
    // control instead of passing a fixture as a completed course.
    await ctx.wait(()=>bot.entity.position.z<z-20,5000);
    await ctx.delay(600);
    const {press}=require("./navigation-smoke.cjs");
    const control={fn:"game/lobby", facing:"west", pos:new Vec3(x+3,102,z-23)};
    await press(bot,control);
    try { await ctx.wait(()=>Math.abs(bot.entity.position.x)<2 && Math.abs(bot.entity.position.z-.5)<2,2500); }
    catch { await ctx.delay(1100); await press(bot,control); await ctx.wait(()=>Math.abs(bot.entity.position.x)<2 && Math.abs(bot.entity.position.z-.5)<2); }
  } else await exit(x,z);
  return wins>0;
}

async function testRoutes(ctx) {
  const results=[];
  for (const [id,offsets,deltas] of [
    [7,[-17,-12,-7,-2,3],[0,1,-1,0,0]],
    [8,[-17,-11,-5,0,6],[0,1,-1,0,0]],
    [9,[-17,-10,-3,4,11],[0,0,0,0,0]],
    [38,[-17],[0]],
  ]) {
    if (process.env.CRAFTGYM_ROUTE_CASES && !process.env.CRAFTGYM_ROUTE_CASES.split(",").includes(String(id))) continue;
    results.push([key(id), await runJumps(ctx,id,offsets,deltas)]);
  }
  console.log("ROUTE_RESULTS",JSON.stringify(results));
  assert(results.every(([,v])=>v),"Some normal-input routes not verified");
}
module.exports=testRoutes;
