// Unit tests for the extension's "My numbers" parser. Run: node tests/js/parse.test.js
const fs = require("fs");
const path = require("path");
const assert = require("assert");
const src = fs.readFileSync(path.join(__dirname, "../../extension/filler.js"), "utf8");
const grab = (name) => src.match(new RegExp(`  function ${name}\\([\\s\\S]*?\\n  }\\n`))[0];

function load(game) {
  const BONUS = game === "megamillions" ? "Mega Ball" : "Powerball";
  const RANGE = game === "megamillions" ? { white: 70, bonus: 24 } : { white: 69, bonus: 26 };
  return new Function("BONUS", "RANGE", `${grab("parseLine")}\n${grab("parseMany")}\nreturn { parseLine, parseMany };`)(BONUS, RANGE);
}

let passed = 0;
function ok(desc, fn) { fn(); passed++; }

const pb = load("powerball");
const mm = load("megamillions");
const line = (r) => r.line && `${r.line.whites.join(" ")}+${r.line.bonus}`;

ok("plus sign", () => assert.strictEqual(line(pb.parseLine("3 21 42 44 58 + 23")), "3 21 42 44 58+23"));
ok("commas and PB word", () => assert.strictEqual(line(pb.parseLine("58,3,21,42,44 PB 23")), "3 21 42 44 58+23"));
ok("dashes and leading zeros", () => assert.strictEqual(line(pb.parseLine("03-21-42-44-58 pb 07")), "3 21 42 44 58+7"));
ok("six plain numbers", () => assert.strictEqual(line(pb.parseLine("3 21 42 44 58 23")), "3 21 42 44 58+23"));
ok("Powerball word", () => assert.strictEqual(line(pb.parseLine("1 2 3 4 5 powerball 26")), "1 2 3 4 5+26"));
ok("mega ball word", () => assert.strictEqual(line(mm.parseLine("10 20 30 40 70 mega ball 24")), "10 20 30 40 70+24"));
ok("MB word", () => assert.strictEqual(line(mm.parseLine("10 20 30 40 50 MB 1")), "10 20 30 40 50+1"));
ok("sorted output", () => assert.deepStrictEqual(pb.parseLine("60 5 33 12 1 + 9").line.whites, [1, 5, 12, 33, 60]));

ok("empty", () => assert.match(pb.parseLine("  ").error, /Empty/));
ok("too few", () => assert.match(pb.parseLine("1 2 3 4 + 5").error, /exactly 5 white/));
ok("too many", () => assert.match(pb.parseLine("1 2 3 4 5 6 7").error, /found 7/));
ok("two bonus", () => assert.match(pb.parseLine("1 2 3 4 5 + 6 7").error, /exactly one Powerball/));
ok("white out of range PB", () => assert.match(pb.parseLine("1 2 3 4 70 + 5").error, /1-69.*70/));
ok("white 70 fine in MM", () => assert.ok(mm.parseLine("1 2 3 4 70 + 5").line));
ok("bonus out of range PB", () => assert.match(pb.parseLine("1 2 3 4 5 + 27").error, /Powerball must be 1-26/));
ok("bonus 25 bad in MM", () => assert.match(mm.parseLine("1 2 3 4 5 + 25").error, /Mega Ball must be 1-24/));
ok("zero", () => assert.match(pb.parseLine("0 2 3 4 5 + 6").error, /out of range/));
ok("duplicates", () => assert.match(pb.parseLine("1 1 3 4 5 + 6").error, /different/));
ok("bonus may repeat a white", () => assert.ok(pb.parseLine("1 2 3 4 5 + 5").line));

ok("many lines, newline and ;", () => {
  const r = pb.parseMany("1 2 3 4 5 + 6\n7 8 9 10 11 + 12; 13 14 15 16 17 + 99");
  assert.strictEqual(r.length, 3);
  assert.ok(r[0].line && r[1].line);
  assert.match(r[2].error, /1-26/);
  assert.strictEqual(r[2].text, "13 14 15 16 17 + 99");
});
ok("blank rows ignored", () => assert.strictEqual(pb.parseMany("\n\n1 2 3 4 5 + 6\n\n").length, 1));

console.log(`parse tests: ${passed} passed`);
