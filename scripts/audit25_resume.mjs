// Completa estados ya alcanzados por la interfaz; nunca restaura ni simula acciones SQL.
import fs from "node:fs/promises";
import path from "node:path";
import assert from "node:assert/strict";
import { chromium } from "../frontend/node_modules/playwright/index.mjs";
const root = path.resolve(import.meta.dirname, "..");
const f = JSON.parse(
  await fs.readFile(
    path.join(root, ".local/fase25/fixtures-local-final.json"),
    "utf8",
  ),
);
assert.equal(f.base_url, "http://localhost:8517");
const out = path.join(root, ".local/fase25/local-resume");
await fs.mkdir(out, { recursive: true });
const b = await chromium.launch({ channel: "chrome", headless: true });
const c = await b.newContext({
  viewport: { width: 1440, height: 900 },
  timezoneId: "America/Lima",
});
const p = await c.newPage();
const results = [],
  requests = [];
let code;
p.on("response", (r) => {
  if (r.url().startsWith(f.base_url + "/api/"))
    requests.push({
      code,
      method: r.request().method(),
      path: new URL(r.url()).pathname.replace(
        /(\/certificados\/verificar\/).*/,
        "$1[CODIGO OMITIDO]",
      ),
      status: r.status(),
    });
});
async function ready() {
  await p.locator("main h1,main h2,main [role=alert]").first().waitFor();
  await p.locator("[role=status]").waitFor({ state: "hidden" });
}
async function go(url) {
  await p.goto(f.base_url + url);
  await ready();
}
async function get(url) {
  const r = await p.evaluate(async (url) => {
    const r = await fetch("/api/v1" + url, { cache: "no-store" });
    return { status: r.status, data: await r.json() };
  }, url);
  assert.equal(r.status, 200);
  return r.data;
}
async function op(method, part, action) {
  const response = p.waitForResponse(
    (r) =>
      r.url().startsWith(f.base_url + "/api/v1") &&
      r.url().includes(part) &&
      r.request().method() === method,
  );
  await action();
  const r = await response;
  assert.equal(r.status(), 200);
  await p.locator("[role=status]").waitFor({ state: "hidden" });
  return r;
}
async function shot(name) {
  await p.screenshot({
    path: path.join(out, code + "-" + name + ".png"),
    fullPage: true,
    animations: "disabled",
  });
}
async function test(id, run) {
  code = id;
  try {
    results.push({
      code,
      status: "Aprobado",
      detail: await run(),
      source:
        "Seguimiento local de estado tras corregir observadores; combinado con ejecución inicial conservada",
      persistence:
        "Comprobada por lectura y recarga; acciones iniciales referenciadas explícitamente",
    });
  } catch (e) {
    results.push({ code, status: "Fallido", error: e.message });
  }
}
const log = await fs.readFile(
  path.join(root, ".runtime/server-functional.out.log"),
  "utf8",
);
function originalStatus(method, url) {
  assert.ok(
    log.includes(method + " /api/v1" + url + ' HTTP/1.1" 200 OK'),
    "Falta evidencia HTTP inicial " + method + " " + url,
  );
  return 200;
}
try {
  await go("/acceso");
  await p.locator("#username").fill(f.accounts.organizacion.username);
  await p.locator("#password").fill(f.accounts.organizacion.password);
  await p.locator("form button.btn-primary").click();
  await p.waitForURL("**/panel/organizacion");
  await ready();
  const user = await get("/auth/me");
  assert.equal(user.username, "ts_organizacion");
  assert.equal(user.rol, "organizacion");
  await test("TC121", async () => {
    const list = (await get("/organizacion/actividades")).filter(
      (r) => r.titulo === "Auditoria25 local UI publish",
    );
    assert.equal(list.length, 1);
    const a = list[0];
    assert.equal(a.estado, "publicada");
    assert.equal(
      a.imagen_url,
      "https://images.unsplash.com/photo-1441974231531-c6227db76b6e",
    );
    const publish = originalStatus(
      "POST",
      "/organizacion/actividades/" + a.id_actividad + "/publicar",
    );
    await go("/panel/organizacion");
    await p
      .getByRole("button", { name: "Nueva actividad", exact: true })
      .click();
    await p.locator("#title").fill("Comprobación de formulario sin guardar");
    await p
      .locator("#description")
      .fill("Comprobación cronológica de auditoría.");
    await p.locator("#place").fill("Huancayo");
    const start = new Date(Date.now() + 3 * 86400000)
        .toISOString()
        .slice(0, 16),
      end = new Date(Date.now() + 3 * 86400000 + 7200000)
        .toISOString()
        .slice(0, 16);
    await p.locator("#start").fill(start);
    await p.locator("#end").fill(start);
    await p.locator("#date-error").waitFor();
    assert.equal(
      await p.getByRole("button", { name: "Guardar borrador" }).isDisabled(),
      true,
    );
    await shot("fechas-invalidas");
    await p.locator("#end").fill(end);
    await p.waitForFunction(
      () => !document.querySelector("app-activity-form button").disabled,
    );
    assert.equal(
      await p.getByRole("button", { name: "Guardar borrador" }).isEnabled(),
      true,
    );
    await go("/actividades/" + a.id_actividad);
    await p.evaluate(async () => {
      for (const i of document.images) i.loading = "eager";
      await Promise.all(
        [...document.images].map((i) => i.decode().catch(() => {})),
      );
    });
    assert.equal(
      await p
        .locator(".detail-image img")
        .evaluate((i) => i.complete && i.naturalWidth > 0),
      true,
    );
    await shot("imagen-publica");
    await p.reload();
    await ready();
    const after = await get("/organizacion/actividades/" + a.id_actividad);
    assert.equal(after.estado, "publicada");
    assert.equal(after.imagen_url, a.imagen_url);
    await shot("publicada");
    return {
      initialRun:
        "local-business/results.json, TC121 y captura fechas-invalidas",
      originalPublishHTTP: publish,
      oneCreatedActivity: true,
      state: "publicada",
      imagePersisted: true,
      imageOrFallbackLoaded: true,
      datesEqualBlocked: true,
      validDatesEnableSave: true,
      reload: true,
      noSecondCreateOrPublish: true,
    };
  });
  await test("TC123", async () => {
    const id = f.activities.certificate.id,
      iid = f.enrollments.certificate;
    const list = await get(
      "/organizacion/actividades/" + id + "/inscripciones",
    );
    const before = list.find((r) => r.id_inscripcion === iid);
    assert.equal(before.asistio, true);
    assert.equal(
      (await get("/organizacion/actividades/" + id)).estado,
      "finalizada",
    );
    const attendance = originalStatus(
        "PUT",
        "/organizacion/inscripciones/" + iid + "/asistencia",
      ),
      finish = originalStatus(
        "POST",
        "/organizacion/actividades/" + id + "/finalizar",
      );
    await go("/panel/organizacion/actividad/" + id);
    await p.getByRole("button", { name: "Certificados", exact: true }).click();
    await op(
      "POST",
      "/organizacion/inscripciones/" + iid + "/certificado",
      () => p.getByRole("button", { name: "Emitir certificado" }).click(),
    );
    const cert = (
      await get("/organizacion/actividades/" + id + "/inscripciones")
    ).find((r) => r.id_inscripcion === iid);
    assert.ok(cert.codigo_verificacion);
    await p.getByRole("button", { name: "Ver certificado" }).click();
    await p.locator("app-certificate").waitFor();
    await shot("emitido");
    await p.reload();
    await ready();
    assert.equal(
      (await get("/organizacion/actividades/" + id + "/inscripciones")).find(
        (r) => r.id_inscripcion === iid,
      ).codigo_verificacion,
      cert.codigo_verificacion,
    );
    await go("/verificar-certificado");
    await p.locator("#code").fill(cert.codigo_verificacion);
    const response = await op("GET", "/certificados/verificar/", () =>
      p.getByRole("button", { name: "Verificar", exact: true }).click(),
    );
    const data = await response.json();
    assert.equal(data.titulo, f.activities.certificate.title);
    assert.ok(!("nombre" in data) && !("apellidos" in data));
    await p.getByRole("heading", { name: "Certificado válido" }).waitFor();
    await shot("verificado");
    return {
      initialRun: "local-business/results.json, TC123 y captura asistencia",
      originalAttendanceHTTP: attendance,
      originalFinishHTTP: finish,
      asistio: true,
      state: "finalizada",
      emitHTTP: 200,
      certificatePersists: true,
      publicVerify: 200,
      publicNamesAbsent: true,
      noRepeatedAttendanceOrFinish: true,
      reload: true,
    };
  });
} finally {
  await b.close();
  await fs.writeFile(
    path.join(out, "results.json"),
    JSON.stringify(results, null, 2),
  );
  await fs.writeFile(
    path.join(out, "requests.json"),
    JSON.stringify(requests, null, 2),
  );
  console.log(JSON.stringify(results, null, 2));
  if (results.some((x) => x.status === "Fallido")) process.exitCode = 1;
}
