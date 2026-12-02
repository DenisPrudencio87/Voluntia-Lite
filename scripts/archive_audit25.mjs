import fs from "node:fs/promises";
import path from "node:path";
import crypto from "node:crypto";
import { chromium } from "../frontend/node_modules/playwright/index.mjs";
const root = path.resolve(import.meta.dirname, "..");
const label = process.argv[2];
if (!/^batch[1-6]$/.test(label)) throw Error("Indicar batch1..batch6");
const source = path.join(root, "testsprite_tests");
const dest = path.join(root, ".local/fase25", label);
if (process.argv[3] !== "--existing")
  await fs.cp(source, dest, { recursive: true, force: true });
const results = JSON.parse(
  await fs.readFile(path.join(dest, "tmp/test_results.json"), "utf8"),
);
const browser = await chromium.launch({ channel: "chrome", headless: true });
const context = await browser.newContext();
const index = [];
try {
  for (const r of results) {
    const code = r.title.split("-")[0];
    if (!/^TC1\d{2}$/.test(code))
      throw Error("El reporte todavía no pertenece a la tanda de auditoría");
    if (!r.testVisualization) {
      index.push({ code, status: "Sin enlace de grabación" });
      continue;
    }
    try {
      const response = await context.request.get(r.testVisualization, {
        timeout: 45000,
      });
      if (!response.ok()) {
        index.push({ code, status: response.status() });
        continue;
      }
      const bytes = await response.body(),
        file = code + ".webm";
      await fs.mkdir(path.join(dest, "videos"), { recursive: true });
      await fs.writeFile(path.join(dest, "videos", file), bytes);
      index.push({
        code,
        status: response.status(),
        file: "videos/" + file,
        bytes: bytes.length,
        sha256: crypto.createHash("sha256").update(bytes).digest("hex"),
      });
    } catch (e) {
      index.push({ code, status: "No recuperado", error: e.name });
    }
  }
} finally {
  await browser.close();
}
await fs.writeFile(
  path.join(dest, "videos-index.json"),
  JSON.stringify(index, null, 2),
);
console.log(
  JSON.stringify(
    {
      batch: label,
      results: results.map((r) => ({
        code: r.title.split("-")[0],
        status: r.testStatus,
      })),
      recordings: index.map((v) => ({
        code: v.code,
        status: v.status,
        bytes: v.bytes,
      })),
    },
    null,
    2,
  ),
);
