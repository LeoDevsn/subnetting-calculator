import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { calculate } from "../web/calculator.js";
import { didacticSteps } from "../web/didactic.js";

test("passos didáticos do site e do Python são iguais em todos os prefixos", () => {
  const cases = [];
  for (let prefix = 0; prefix <= 32; prefix++) {
    for (const ip of ["0.0.0.0", "255.255.255.255", "192.168.106.25"])
      cases.push([ip, prefix]);
  }
  const reference = spawnSync(
    process.env.PYTHON || "python",
    [
      "-c",
      "import json,sys; from ipv4calc.core import calculate,didactic_steps; print(json.dumps([didactic_steps(calculate(*case)) for case in json.load(sys.stdin)]))",
    ],
    {
      input: JSON.stringify(cases),
      encoding: "utf8",
      maxBuffer: 8 * 1024 * 1024,
      env: { ...process.env, PYTHONIOENCODING: "utf-8" },
    },
  );
  assert.equal(reference.status, 0, reference.stderr);
  const expected = JSON.parse(reference.stdout);
  cases.forEach(([ip, prefix], i) =>
    assert.deepEqual(
      didacticSteps(calculate(ip, prefix)),
      expected[i],
      `${ip}/${prefix}`,
    ),
  );
});

test("o exemplo /26 e a imagem /22 mostram intervalo e listas intermediárias", () => {
  const steps = didacticSteps(calculate("192.168.106.25", 22));
  const text = steps.flatMap((s) => s.calculations).join("\n");
  for (const value of [
    "24 - 22 = 2",
    "2 ** 2 = 4",
    "256 - 4 = 252",
    "106 // 4 = 26",
    "26 × 4 = 104",
    "104 + 4 - 1 = 107",
    "[192, 168, 104, 25]",
    "[192, 168, 107, 255]",
  ]) {
    assert.ok(text.includes(value), value);
  }
  assert.doesNotMatch(text, /piso\(|323226/);
  const example = didacticSteps(calculate("192.168.10.130", 26))
    .flatMap((s) => s.calculations)
    .join("\n");
  assert.match(example, /130 \/\/ 64 = 2/);
  assert.match(example, /2 × 64 = 128/);
  assert.match(example, /128 \+ 64 - 1 = 191/);
});
