// this script was used to generate the content for the run-all-simulations script files
const fs = require("fs");

let cmd = `python run.py --steps 1000 --consensus 0 --strikes 0 --badrobot 0 --brokencharger 0 --seed 21640 --csvfilename .csv`;
fs.writeFileSync("run-all.bat", cmd + "\n");

const consensus = [0, 1, 3, 5];
const strikes = [1, 3, 5];
const randomSeeds = [
  21640, 21641, 21642, 21643, 21644, 21645, 21646, 21647, 21648, 21649,
];

for (const c of consensus) {
  for (const s of strikes) {
    for (const rs of randomSeeds) {
      let cmd = `python run.py --steps 1000 --consensus ${c} --strikes ${s} --badrobot 1 --brokencharger 0 --seed ${rs} --csvfilename bad_robot.csv`;
      fs.writeFileSync("run-all.bat", cmd + "\n", { flag: 'a' });
    }
  }
}
for (const c of consensus) {
  for (const s of strikes) {
    for (const rs of randomSeeds) {
      let cmd = `python run.py --steps 1000 --consensus ${c} --strikes ${s} --badrobot 0 --brokencharger 1 --seed ${rs} --csvfilename broken_charger.csv`;
      fs.writeFileSync("run-all.bat", cmd + "\n", { flag: 'a' });
    }
  }
}

console.log('done');