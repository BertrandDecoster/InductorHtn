// Build with the game's own curriculum kit, with output isolated in this prototype.
const fs = require("node:fs");
const path = require("node:path");
const os = require("node:os");
const game = path.resolve(__dirname, "../../../../companions-loop");
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "coop-gate-"));
process.on("exit", () => fs.rmSync(tmp, {recursive:true, force:true}));
const tools = path.join(tmp, "tools/levels");
const out = process.argv[2] || path.join(__dirname, "assets");
fs.mkdirSync(tools, {recursive:true});
fs.mkdirSync(path.join(tmp, "assets"));
fs.mkdirSync(out, {recursive:true});
process.env.BUILD_LEVEL_RULES = path.join(game, "build/Release/build_level_rules.exe");
for (const file of ["curriculumkit", "conceptkit", "levelkit", "traits"]) {
  const src = path.join(game, "tools/levels", file + ".js");
  fs.copyFileSync(src, path.join(tools, file + ".js"));
}
const {curriculumLevel, ANN_DASH, BOB_TELEPORT} = require(path.join(tools, "curriculumkit"));
const book = {
  dash: ANN_DASH,
  teleport: BOB_TELEPORT,
  spark: {...BOB_TELEPORT, name:"spark", targeting:"ground", range:3, motion:"push_out", distance:1},
};
function course() {
  const level = "relay";
  const map = [
    "#########################",
    "#L..p.###############.###",
    "#..TS.####..#b.##f.k..hR#",
    "#.12cD_.qGGDBB.T......###",
    "#.....###########.....###",
    "#.....###################",
    "#########################",
  ];
  const at = ch => {
    const row = map.findIndex(line => line.includes(ch));
    return {row, col:map[row].indexOf(ch)};
  };
  curriculumLevel({
    level, title:"THE RELAY",
    shows:"Use permanent skill stations to cross the works and defeat the keeper.",
    goal:"Stand on D, T or S and press E to load. Gate: both yard plates + electrify L together. The north plate holds the bridge. Defeat the keeper before it returns to R. Dash breaks its shield, then protection lasts 4 turns.",
    map, companions:[{ch:"1",name:"ann"},{ch:"2",name:"bob"}], companionHp:2,
    skills:[book.dash, book.teleport, {...book.spark, distance:2}], holesSwallow:true,
    plates:{west:"p",east:"q",north:"b"},
    locks:[{ch:"L",name:"lock"},{ch:"R",name:"pylon"}],
    gates:[
      {name:"gate",ch:"G",plates:["west","east"],locks:[{name:"lock",tag:"electrified"}]},
      {name:"bridge",ch:"B",plates:["north"],kind:"Hazard",whileHeld:true},
    ],
    crates:[{ch:"c",name:"crate",weight:2,pushed:true,hp:99,fields:{immune:["provoked"]}}],
    enemies:[{ch:"k",name:"keeper",hp:2,kind:"Goblin",notice:0,giveUp:40,hasAttack:false}],
    agentData:{keeper:{params:{bump:2,shield_protection:4,shield:1},
      fsm:{patrol_index:1,patrol_path:[at("h"),at("f")]}}},
    combo:{plain:true,npcGlyphs:{lock:"L ",crate:"CC",pylon:"R "},
      stations:{D:"dash",T:"teleport",S:"spark"}},
    concept:["tagStatus(electrified, stunned, 1)","enemy(keeper)"],
  });
  fs.copyFileSync(path.join(__dirname, "relay.htn"), path.join(out, "relay.htn"));
  const intent = JSON.parse(fs.readFileSync(path.join(tmp, "assets/relay.intent.json")));
  intent.goalId = "defeat";
  intent.notes = "The Relay. Source: prototypes/coop-play/gate/build.js";
  fs.writeFileSync(path.join(out, "relay.intent.json"), JSON.stringify(intent,null,2));
  fs.copyFileSync(path.join(tmp, "assets/relay.snapshot.json"), path.join(out, "relay.snapshot.json"));
}
course();
for (const [a,b] of [["dash","teleport"], ["dash","spark"], ["teleport","spark"]]) {
  const level = a + "_" + b;
  curriculumLevel({
    level, title:"THE COUNTERWEIGHT",
    shows:"Both plates must be held while the lock is lit.",
    goal:"Both reach <>. Hold both P and electrify L in the same turn. Push in line or dash into the crate. It fills a hole. The gate stays open.",
    map:[
      "##############",
      "#L..p.########",
      "#.....########",
      "#.12c._.qGGXX#",
      "#.....########",
      "#.....########",
      "##############",
    ],
    companions:[{ch:"1",name:"ann",skill:a},{ch:"2",name:"bob",skill:b}],
    skills:[book[a], book[b]],
    plates:{west:"p",east:"q"},
    locks:[{ch:"L",name:"lock"}],
    gates:[{name:"gate",ch:"G",plates:["west","east"],locks:[{name:"lock",tag:"electrified"}]}],
    holesSwallow:true,
    crates:[{ch:"c",name:"crate",weight:2,pushed:true,hp:99}],
    combo:{npcGlyphs:{lock:"L ",crate:"CC"}},
    concept:["plateOpens(west, gate)", "plateOpens(east, gate)", "locked(gate)", "canFillHole(crate)"],
  });
  const rules = fs.readFileSync(path.join(__dirname, "gate.htn"), "utf8")
    .replace("hasSkill(ann, dashSkill). hasSkill(bob, teleportSkill).",
             `hasSkill(ann, ${a}Skill). hasSkill(bob, ${b}Skill).`);
  fs.writeFileSync(path.join(out, level+".htn"), rules);
  const intent = JSON.parse(fs.readFileSync(path.join(tmp, "assets", level+".intent.json")));
  intent.goalId = "everyoneReaches";
  intent.notes = "Counterweight. Source: prototypes/coop-play/gate/build.js";
  fs.writeFileSync(path.join(out, level+".intent.json"), JSON.stringify(intent,null,2));
  const name = level + ".snapshot.json";
  fs.copyFileSync(path.join(tmp,"assets",name),path.join(out,name));
}

