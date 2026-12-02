import fs from "node:fs/promises";
import path from "node:path";
import assert from "node:assert/strict";
import { chromium } from "../frontend/node_modules/playwright/index.mjs";
const root = path.resolve(import.meta.dirname, "..");
const fixtureFile = process.env.AUDIT25_FIXTURE || "fixtures-local.json";
assert.ok(
  ["fixtures-local.json", "fixtures-local-final.json"].includes(fixtureFile),
);
const f = JSON.parse(
  await fs.readFile(path.join(root, ".local/fase25", fixtureFile), "utf8"),
);
assert.equal(f.base_url, "http://localhost:8517");
const runLabel = process.env.AUDIT25_RUN || "local";
assert.match(runLabel, /^local(?:-[a-z0-9-]+)?$/);
const selected = new Set(process.argv.slice(2));
const out = path.join(root, ".local/fase25", runLabel);
await fs.mkdir(out, { recursive: true });
const cases = JSON.parse(
  await fs.readFile(path.join(root, "scripts/audit25_cases.json"), "utf8"),
);
const browser = await chromium.launch({ channel: "chrome", headless: true });
const sessions = new Map();
const results = [];
const requests = [];
let current;
function instrument(p) {
  p.on("response", (r) => {
    if (r.url().startsWith(f.base_url + "/api/"))
      requests.push({
        code: current,
        method: r.request().method(),
        path: new URL(r.url()).pathname.replace(
          /(\/certificados\/verificar\/).*/,
          "$1[CODIGO OMITIDO]",
        ),
        status: r.status(),
        observedAt: new Date().toISOString(),
      });
  });
}
async function api(p, url, method = "GET", body) {
  return p.evaluate(
    async ({ url, method, body }) => {
      const headers = {};
      if (method !== "GET") {
        const token = await (await fetch("/api/v1/auth/csrf")).json();
        headers["X-CSRF-Token"] = token.csrf_token;
        headers["Content-Type"] = "application/json";
      }
      const r = await fetch("/api/v1" + url, {
        method,
        headers,
        ...(body ? { body: JSON.stringify(body) } : {}),
      });
      const data = await r.json();
      return { status: r.status, data };
    },
    { url, method, body },
  );
}
async function read(p, url) {
  const r = await api(p, url);
  assert.equal(r.status, 200, url);
  return r.data;
}
async function ready(p) {
  await p.locator("main h1,main h2,main [role=alert]").first().waitFor();
  await p.locator("[role=status]").waitFor({ state: "hidden" });
}
async function go(p, url) {
  await p.goto(f.base_url + url);
  await ready(p);
}
async function identity(p, account, role) {
  const r = await read(p, "/auth/me");
  assert.equal(r.username, account.username);
  assert.equal(r.rol, role);
  assert.equal(r.activo, true);
  return { username: r.username, rol: r.rol, activo: r.activo };
}
async function login(account, role) {
  const context = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    locale: "es-PE",
    timezoneId: "America/Lima",
  });
  const p = await context.newPage();
  instrument(p);
  await go(p, "/acceso");
  await p.locator("#username").fill(account.username);
  await p.locator("#password").fill(account.password);
  const response = p.waitForResponse(
    (r) =>
      r.url().endsWith("/api/v1/auth/login") && r.request().method() === "POST",
  );
  await p.locator("form button").filter({ hasText: "Iniciar sesión" }).click();
  assert.equal((await response).status(), 200);
  await p.waitForURL("**/panel/**");
  await ready(p);
  await identity(p, account, role);
  return { context, p };
}
async function session(role) {
  if (!sessions.has(role))
    sessions.set(
      role,
      await login(
        f.accounts[role],
        role === "ts_otra_org" ? "organizacion" : role,
      ),
    );
  return sessions.get(role).p;
}
async function capture(p, name) {
  await p.locator("[role=status]").waitFor({ state: "hidden" });
  await p.screenshot({
    path: path.join(out, current + "-" + name + ".png"),
    fullPage: true,
    animations: "disabled",
  });
}
async function operation(p, method, part, action, status = 200) {
  const response = p.waitForResponse(
    (r) =>
      r.url().startsWith(f.base_url + "/api/v1") &&
      r.url().includes(part) &&
      r.request().method() === method,
  );
  await action();
  const r = await response;
  assert.equal(r.status(), status);
  await p.locator("[role=status]").waitFor({ state: "hidden" });
  return r;
}
async function manage(p, key, tab = "Inscripciones") {
  await go(p, "/panel/organizacion/actividad/" + f.activities[key].id);
  await p.getByRole("button", { name: tab, exact: true }).click();
  await p.locator("[role=status]").waitFor({ state: "hidden" });
}
async function enrollment(p, key) {
  const rows = await read(
    p,
    "/organizacion/actividades/" + f.activities[key].id + "/inscripciones",
  );
  return rows.find((r) => r.id_inscripcion === f.enrollments[key]);
}
async function test(code, task) {
  if (selected.size && !selected.has(code)) return;
  current = code;
  const c = cases.find((c) => c.id === code);
  try {
    const detail = await task();
    results.push({
      code,
      title: c.title,
      status: "Aprobado",
      expected: c.expected,
      detail,
      persistence: detail.persistence ?? "Comprobada según detalle",
      source:
        "Playwright local, colección " +
        fixtureFile +
        "; no es ejecución TestSprite",
    });
  } catch (e) {
    results.push({
      code,
      title: c.title,
      status: e.blocked ? "Bloqueado" : "Fallido",
      expected: c.expected,
      error: e.message,
      source: "Playwright local",
    });
  }
  await fs.writeFile(
    path.join(out, "results.json"),
    JSON.stringify(results, null, 2),
  );
}
try {
  for (const [code, role, url, title] of [
    ["TC101", "administrador", "/panel/admin", "Una comunidad en acción."],
    ["TC102", "organizacion", "/panel/organizacion", "Iniciativa del Valle"],
    ["TC103", "voluntario", "/panel/voluntario", "Hola,"],
  ])
    await test(code, async () => {
      const p = await session(role);
      assert.equal(new URL(p.url()).pathname, url);
      assert.ok((await p.locator("main").innerText()).includes(title));
      await p.reload();
      await ready(p);
      const user = await identity(p, f.accounts[role], role);
      assert.equal(new URL(p.url()).pathname, url);
      await capture(p, "sesion");
      return { identity: user, panel: url, reload: true };
    });
  await test("TC104", async () => {
    const c = await browser.newContext();
    const p = await c.newPage();
    instrument(p);
    await go(p, "/acceso");
    await p.locator("#username").fill(f.accounts.voluntario.username);
    await p.locator("#password").fill("Incorrecta_para_auditoria_25");
    await operation(
      p,
      "POST",
      "/auth/login",
      () =>
        p.locator("form button").filter({ hasText: "Iniciar sesión" }).click(),
      401,
    );
    assert.match(
      await p.locator("[role=alert]").innerText(),
      /Usuario o contraseña incorrectos/,
    );
    assert.equal((await api(p, "/auth/me")).status, 401);
    await p.reload();
    await ready(p);
    assert.equal((await api(p, "/auth/me")).status, 401);
    await capture(p, "rechazo");
    await c.close();
    return {
      login: 401,
      meAfter: 401,
      meAfterReload: 401,
      persistence: "Ausencia de sesión comprobada tras recarga",
    };
  });
  await test("TC105", async () => {
    const p = await session("voluntario");
    const before = await identity(p, f.accounts.voluntario, "voluntario");
    for (const url of ["/panel/admin", "/panel/organizacion"]) {
      await go(p, url);
      assert.equal(new URL(p.url()).pathname, "/acceso");
    }
    const a = await api(p, "/admin/usuarios"),
      o = await api(p, "/organizacion/resumen");
    assert.equal(a.status, 403);
    assert.equal(o.status, 403);
    assert.deepEqual(
      await identity(p, f.accounts.voluntario, "voluntario"),
      before,
    );
    await capture(p, "denegado");
    return {
      admin: 403,
      organization: 403,
      identity: before,
      persistence: "Identidad original conservada",
    };
  });
  await test("TC106", async () => {
    const c = await browser.newContext();
    const p = await c.newPage();
    instrument(p);
    await go(p, "/registro");
    const v = f.register;
    for (const [id, value] of [
      ["reg-name", v.name],
      ["reg-surname", v.surname],
      ["reg-user", v.username],
      ["reg-pass", v.password],
      ["reg-confirm", v.password],
      ["reg-dni", v.dni],
    ])
      await p.locator("#" + id).fill(value);
    await p.locator("[formcontrolname=acepta_privacidad]").check();
    await operation(
      p,
      "POST",
      "/auth/registro/voluntario",
      () => p.locator("form button.btn-primary").last().click(),
      202,
    );
    await p.waitForURL("**/acceso");
    await p.locator("#username").fill(v.username);
    await p.locator("#password").fill(v.password);
    await operation(p, "POST", "/auth/login", () =>
      p.locator("form button").filter({ hasText: "Iniciar sesión" }).click(),
    );
    await p.waitForURL("**/panel/voluntario");
    await p.reload();
    await ready(p);
    const user = await identity(p, v, "voluntario");
    await capture(p, "nueva-cuenta");
    await c.close();
    return { registration: 202, login: 200, identity: user, reload: true };
  });
  await test("TC107", async () => {
    const p = await session("voluntario");
    const before = (await read(p, "/voluntario/inscripciones")).filter(
      (r) => r.id_actividad === f.activities.duplicate.id,
    );
    assert.equal(before.length, 1);
    await go(p, "/actividades/" + f.activities.duplicate.id);
    await operation(
      p,
      "POST",
      "/actividades/" + f.activities.duplicate.id + "/inscripciones",
      () => p.getByRole("button", { name: "Inscribirme", exact: true }).click(),
      409,
    );
    await p.reload();
    await ready(p);
    const after = (await read(p, "/voluntario/inscripciones")).filter(
      (r) => r.id_actividad === f.activities.duplicate.id,
    );
    assert.equal(after.length, 1);
    assert.equal(after[0].id_inscripcion, before[0].id_inscripcion);
    assert.equal(after[0].estado, "pendiente");
    await capture(p, "duplicada");
    return {
      response: 409,
      rows: 1,
      idUnchanged: true,
      state: "pendiente",
      reload: true,
    };
  });
  await test("TC108", async () => {
    const p = await session("voluntario");
    await go(p, "/panel/voluntario");
    const row = p
      .getByRole("row")
      .filter({ hasText: f.activities.cancel.title });
    p.once("dialog", (d) => d.accept());
    await operation(
      p,
      "POST",
      "/voluntario/inscripciones/" + f.enrollments.cancel + "/cancelar",
      () => row.getByRole("button", { name: "Cancelar inscripción" }).click(),
    );
    await p.reload();
    await ready(p);
    await row.getByText("cancelada", { exact: true }).waitFor();
    let list = await read(p, "/voluntario/inscripciones");
    assert.equal(
      list.find((r) => r.id_inscripcion === f.enrollments.cancel).estado,
      "cancelada",
    );
    await capture(p, "cancelada");
    await go(p, "/actividades/" + f.activities.cancel.id);
    await operation(
      p,
      "POST",
      "/actividades/" + f.activities.cancel.id + "/inscripciones",
      () => p.getByRole("button", { name: "Inscribirme", exact: true }).click(),
      409,
    );
    list = await read(p, "/voluntario/inscripciones");
    assert.equal(
      list.find((r) => r.id_inscripcion === f.enrollments.cancel).estado,
      "cancelada",
    );
    return {
      cancel: 200,
      reapply: 409,
      state: "cancelada",
      sameId: true,
      reload: true,
    };
  });
  await test("TC109", async () => {
    const p = await session("voluntario");
    await go(p, "/panel/voluntario");
    const before = await read(p, "/voluntario/certificados");
    assert.ok(before.length > 0);
    await p
      .getByRole("button", { name: "Mis certificados", exact: true })
      .click();
    await p.locator("app-certificate").first().waitFor();
    for (const cert of before)
      assert.ok(
        (await p.locator("main").innerText()).includes(
          cert.codigo_verificacion,
        ),
      );
    assert.equal(await p.locator("app-certificate").count(), before.length);
    await p.reload();
    await ready(p);
    await p
      .getByRole("button", { name: "Mis certificados", exact: true })
      .click();
    assert.deepEqual(await read(p, "/voluntario/certificados"), before);
    await capture(p, "propios");
    return {
      certificates: before.length,
      allRendered: true,
      reload: true,
      identity: await identity(p, f.accounts.voluntario, "voluntario"),
    };
  });
  await test("TC110", async () => {
    const p = await session("organizacion");
    await manage(p, "dni");
    await p
      .getByRole("button", { name: "Ver postulante", exact: true })
      .click();
    await p.locator("app-applicant-card h3").first().waitFor();
    const masked = await p.locator("app-applicant-card").innerText();
    assert.match(masked, /\*{4}\d{4}/);
    const response = await operation(p, "GET", "/postulante/dni", () =>
      p.getByRole("button", { name: "Consultar DNI completo" }).click(),
    );
    const value = (await response.json()).dni;
    assert.match(value, /^\d{8}$/);
    assert.ok(
      (await p.locator("app-applicant-card").innerText()).includes(value),
    );
    await p.getByRole("button", { name: "Ocultar DNI", exact: true }).click();
    await p.getByRole("button", { name: "Cerrar ficha" }).click();
    await p
      .getByRole("button", { name: "Ver postulante", exact: true })
      .click();
    await p.locator("app-applicant-card h3").first().waitFor();
    assert.ok(
      !(await p.locator("app-applicant-card").innerText()).includes(value),
    );
    await capture(p, "enmascarado");
    return {
      reveal: 200,
      format: "ocho dígitos (valor omitido)",
      hiddenAfterReopen: true,
      persistence: "Limpieza visual al cerrar/reabrir, sin alterar identidad",
    };
  });
  await test("TC111", async () => {
    const p = await session("organizacion");
    await manage(p, "reject");
    await operation(
      p,
      "POST",
      "/organizacion/inscripciones/" + f.enrollments.reject + "/rechazar",
      () => p.getByRole("button", { name: "Rechazar", exact: true }).click(),
    );
    await p.reload();
    await ready(p);
    await p.getByRole("button", { name: "Inscripciones", exact: true }).click();
    assert.equal((await enrollment(p, "reject")).estado, "rechazada");
    await p.getByText("rechazada", { exact: true }).waitFor();
    assert.equal(
      (
        await api(
          p,
          "/organizacion/inscripciones/" + f.enrollments.reject + "/postulante",
        )
      ).status,
      404,
    );
    await capture(p, "rechazada");
    return { reject: 200, state: "rechazada", profile: 404, reload: true };
  });
  let foreignBefore;
  await test("TC112", async () => {
    const owner = await session("ts_otra_org");
    foreignBefore = await read(
      owner,
      "/organizacion/actividades/" + f.activities.foreign.id,
    );
    const original = await enrollment(owner, "foreign");
    const p = await session("organizacion");
    const profile = await api(
        p,
        "/organizacion/inscripciones/" + f.enrollments.foreign + "/postulante",
      ),
      dni = await api(
        p,
        "/organizacion/inscripciones/" +
          f.enrollments.foreign +
          "/postulante/dni",
      );
    assert.equal(profile.status, 404);
    assert.equal(dni.status, 404);
    assert.deepEqual(await enrollment(owner, "foreign"), original);
    assert.deepEqual(
      await read(owner, "/organizacion/actividades/" + f.activities.foreign.id),
      foreignBefore,
    );
    await go(p, "/panel/organizacion");
    await capture(p, "propiedad");
    return {
      profile: 404,
      dni: 404,
      ownerStateUnchanged: true,
      persistence: "Lectura independiente del propietario antes/después",
    };
  });
  await test("TC113", async () => {
    const owner = await session("ts_otra_org");
    const before = await read(
      owner,
      "/organizacion/actividades/" + f.activities.foreign.id,
    );
    const p = await session("organizacion");
    await go(p, "/panel/organizacion/actividad/" + f.activities.foreign.id);
    assert.ok(await p.locator("[role=alert]").isVisible());
    assert.equal(
      (await api(p, "/organizacion/actividades/" + f.activities.foreign.id))
        .status,
      404,
    );
    const body = {
      id_categoria: before.id_categoria,
      titulo: "Intento ajeno",
      descripcion: before.descripcion,
      lugar: before.lugar,
      fecha_inicio: before.fecha_inicio,
      fecha_fin: before.fecha_fin,
      cupo_maximo: before.cupo_maximo,
      aire_libre: before.aire_libre,
      imagen_url: before.imagen_url,
    };
    assert.equal(
      (
        await api(
          p,
          "/organizacion/actividades/" + f.activities.foreign.id,
          "PUT",
          body,
        )
      ).status,
      404,
    );
    assert.deepEqual(
      await read(owner, "/organizacion/actividades/" + f.activities.foreign.id),
      before,
    );
    await capture(p, "recurso-ajeno");
    return {
      get: 404,
      put: 404,
      ownerStateUnchanged: true,
      persistence: "Lectura independiente del propietario antes/después",
    };
  });
  await test("TC114", async () => {
    const p = await session("organizacion");
    await manage(p, "withdraw");
    assert.equal(
      (
        await api(
          p,
          "/organizacion/inscripciones/" +
            f.enrollments.withdraw +
            "/postulante",
        )
      ).status,
      200,
    );
    await p.getByRole("button", { name: "Información", exact: true }).click();
    p.once("dialog", (d) => d.accept());
    await operation(
      p,
      "POST",
      "/organizacion/actividades/" + f.activities.withdraw.id + "/cancelar",
      () => p.getByRole("button", { name: "Cancelar actividad" }).click(),
    );
    await p.reload();
    await ready(p);
    assert.equal(
      (await read(p, "/organizacion/actividades/" + f.activities.withdraw.id))
        .estado,
      "cancelada",
    );
    assert.equal((await enrollment(p, "withdraw")).estado, "cancelada");
    for (const suffix of ["/postulante", "/postulante/dni"])
      assert.equal(
        (
          await api(
            p,
            "/organizacion/inscripciones/" + f.enrollments.withdraw + suffix,
          )
        ).status,
        404,
      );
    await capture(p, "acceso-retirado");
    return {
      beforeProfile: 200,
      cancel: 200,
      activity: "cancelada",
      enrollment: "cancelada",
      profile: 404,
      dni: 404,
      reload: true,
    };
  });
  await test("TC115", async () => {
    const p = await session("administrador");
    await go(p, "/panel/admin");
    await p.getByRole("button", { name: "Usuarios", exact: true }).click();
    await p
      .getByRole("button", { name: "Crear voluntario", exact: true })
      .click();
    const v = f.admin_create;
    for (const [id, value] of [
      ["first", v.name],
      ["last", v.surname],
      ["newuser", v.username],
      ["newpassword", v.password],
      ["admin-confirm", v.password],
      ["admin-dni", v.dni],
    ])
      await p.locator("#" + id).fill(value);
    await operation(
      p,
      "POST",
      "/admin/usuarios",
      () => p.locator("form button.btn-primary").first().click(),
      201,
    );
    await p.reload();
    await ready(p);
    await p.getByRole("button", { name: "Usuarios", exact: true }).click();
    await p.locator("#uq").fill(v.username);
    await p.getByRole("button", { name: "Filtrar", exact: true }).click();
    await p.locator("[role=status]").waitFor({ state: "hidden" });
    const users = await read(p, "/admin/usuarios?q=" + v.username);
    assert.equal(users.length, 1);
    assert.equal(users[0].rol, "voluntario");
    assert.equal(users[0].activo, true);
    await p
      .getByRole("row")
      .filter({ hasText: v.username })
      .getByText("Activo", { exact: true })
      .waitFor();
    await capture(p, "usuario-creado");
    const s = await login(v, "voluntario");
    const profile = await read(s.p, "/voluntario/perfil");
    assert.equal(profile.perfil_completo, false);
    await s.context.close();
    return {
      create: 201,
      rows: 1,
      role: "voluntario",
      active: true,
      privacyNotAccepted: true,
      reload: true,
    };
  });
  await test("TC116", async () => {
    const p = await session("administrador");
    const target = f.users.suspend_vol;
    await go(p, "/panel/admin");
    await p.getByRole("button", { name: "Usuarios", exact: true }).click();
    await p.locator("#uq").fill(target.username);
    await p.getByRole("button", { name: "Filtrar", exact: true }).click();
    const row = p.getByRole("row").filter({ hasText: target.username });
    await operation(
      p,
      "PATCH",
      "/admin/usuarios/" + target.id + "/estado",
      () => row.getByRole("button", { name: "Suspender", exact: true }).click(),
    );
    await p.reload();
    await ready(p);
    await p.getByRole("button", { name: "Usuarios", exact: true }).click();
    await row.getByText("Suspendido", { exact: true }).waitFor();
    assert.equal(
      (await read(p, "/admin/usuarios?q=" + target.username))[0].activo,
      false,
    );
    await capture(p, "suspendido");
    const c = await browser.newContext();
    const q = await c.newPage();
    instrument(q);
    await go(q, "/acceso");
    await q.locator("#username").fill(target.username);
    await q.locator("#password").fill(target.password);
    await operation(
      q,
      "POST",
      "/auth/login",
      () =>
        q.locator("form button").filter({ hasText: "Iniciar sesión" }).click(),
      401,
    );
    assert.equal((await api(q, "/auth/me")).status, 401);
    await c.close();
    await operation(
      p,
      "PATCH",
      "/admin/usuarios/" + target.id + "/estado",
      () => row.getByRole("button", { name: "Activar", exact: true }).click(),
    );
    await p.reload();
    await ready(p);
    await p.getByRole("button", { name: "Usuarios", exact: true }).click();
    await row.getByText("Activo", { exact: true }).waitFor();
    assert.equal(
      (await read(p, "/admin/usuarios?q=" + target.username))[0].activo,
      true,
    );
    const restored = await login(target, "voluntario");
    await restored.context.close();
    await capture(p, "reactivado");
    return {
      suspend: 200,
      stateAfterSuspend: false,
      suspendedLogin: 401,
      activate: 200,
      stateAfterActivate: true,
      restoredLogin: 200,
      reloadEachTransition: true,
    };
  });
  for (const [code, key, sequence] of [
    ["TC117", "reject_org", [["Rechazar", "rechazada"]]],
    [
      "TC118",
      "suspend_org",
      [
        ["Suspender", "suspendida"],
        ["Aprobar", "aprobada"],
      ],
    ],
  ])
    await test(code, async () => {
      const p = await session("administrador");
      const target = f.users[key];
      await go(p, "/panel/admin");
      await p
        .getByRole("button", { name: "Organizaciones", exact: true })
        .click();
      const before = await read(p, "/admin/organizaciones");
      const changes = [];
      for (const [button, state] of sequence) {
        const row = p.getByRole("row").filter({ hasText: target.username });
        await operation(
          p,
          "PATCH",
          "/admin/organizaciones/" + f.organizations[key].id + "/estado",
          () => row.getByRole("button", { name: button, exact: true }).click(),
        );
        await p.reload();
        await ready(p);
        await p
          .getByRole("button", { name: "Organizaciones", exact: true })
          .click();
        await row.getByText(state, { exact: true }).waitFor();
        const after = await read(p, "/admin/organizaciones");
        assert.equal(
          after.find((r) => r.id_organizacion === f.organizations[key].id)
            .estado,
          state,
        );
        assert.deepEqual(
          after.filter((r) => r.id_organizacion !== f.organizations[key].id),
          before.filter((r) => r.id_organizacion !== f.organizations[key].id),
        );
        changes.push(state);
        await capture(p, state);
      }
      return {
        changes,
        otherOrganizationsUnchanged: true,
        reloadEachTransition: true,
      };
    });
  await test("TC119", async () => {
    const p = await session("administrador");
    await go(p, "/panel/admin");
    const stats = await read(p, "/admin/estadisticas"),
      users = await read(p, "/admin/usuarios"),
      orgs = await read(p, "/admin/organizaciones"),
      activities = await read(p, "/admin/actividades");
    assert.ok(
      users.length < 200 && activities.length < 200,
      "Listas deben ser completas para contar",
    );
    assert.equal(stats.usuarios_activos, users.filter((r) => r.activo).length);
    assert.equal(
      stats.organizaciones,
      orgs.filter((r) => r.estado === "aprobada" && r.activo).length,
    );
    assert.equal(stats.actividades, activities.length);
    assert.equal(
      stats.actividades_realizadas,
      activities.filter((r) => r.estado === "finalizada").length,
    );
    const cards = await p
      .locator(".stat")
      .evaluateAll((xs) =>
        Object.fromEntries(
          xs.map((x) => [
            x.querySelector("span").textContent.trim().toLowerCase(),
            Number(x.querySelector("strong").textContent),
          ]),
        ),
      );
    for (const [label, value] of Object.entries(stats))
      assert.equal(
        cards[
          label === "organizaciones"
            ? "organizaciones habilitadas"
            : label.replaceAll("_", " ")
        ],
        value,
      );
    await p.reload();
    await ready(p);
    assert.deepEqual(await read(p, "/admin/estadisticas"), stats);
    await capture(p, "indicadores");
    let dbCountsVerified = false;
    if (process.env.AUDIT25_COUNTS === "1") {
      const snapshot = JSON.parse(
        await fs.readFile(
          path.join(root, ".local/fase25/stats-independent.json"),
          "utf8",
        ),
      );
      assert.equal(snapshot.database, "voluntia_lite_functional_test");
      assert.deepEqual(stats, snapshot.counts);
      dbCountsVerified = true;
    }
    return {
      stats,
      dbCountsVerified,
      independentCounts: [
        "usuarios_activos",
        "organizaciones",
        "actividades",
        "actividades_realizadas",
      ],
      otherCounts: dbCountsVerified
        ? "Ocho indicadores contrastados con conteos Python independientes de filas de seis tablas"
        : "UI comparada contra JSON, sin afirmar comprobación SQL independiente",
      reload: true,
    };
  });
  await test("TC120", async () => {
    const c = await browser.newContext();
    const p = await c.newPage();
    instrument(p);
    await go(p, "/actividades/" + f.activities.weather.id);
    const result = await read(
      p,
      "/actividades/" + f.activities.weather.id + "/clima",
    );
    await capture(p, "clima");
    await c.close();
    if (!result.disponible) {
      const e = new Error(
        "Open-Meteo no disponible: fallback observado; no demuestra consumo exitoso",
      );
      e.blocked = true;
      throw e;
    }
    assert.equal(result.fuente, "Open-Meteo");
    for (const key of [
      "temperature_2m_min",
      "temperature_2m_max",
      "precipitation_probability_max",
      "weather_code",
    ])
      assert.equal(typeof result[key], "number");
    return {
      available: true,
      source: result.fuente,
      date: result.fecha,
      temperatures: [result.temperature_2m_min, result.temperature_2m_max],
      persistence:
        "Consulta real elegible; puede usar caché válida del servidor, sin simular proveedor",
    };
  });
  await test("TC121", async () => {
    const p = await session("organizacion");
    await go(p, "/panel/organizacion");
    await p
      .getByRole("button", { name: "Nueva actividad", exact: true })
      .click();
    const title = "Auditoria25 local UI publish";
    for (const [id, value] of [
      ["title", title],
      [
        "description",
        "Participación comunitaria de auditoría con validación cronológica.",
      ],
      ["place", "Huancayo"],
      ["image", "https://images.unsplash.com/photo-1441974231531-c6227db76b6e"],
    ]) {
      const q =
        id === "image"
          ? p.locator("[formcontrolname=imagen_url]")
          : p.locator("#" + id);
      await q.fill(value);
    }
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
    await capture(p, "fechas-invalidas");
    await p.locator("#end").fill(end);
    await operation(
      p,
      "POST",
      "/organizacion/actividades",
      () => p.getByRole("button", { name: "Guardar borrador" }).click(),
      201,
    );
    const created = (await read(p, "/organizacion/actividades")).find(
      (r) => r.titulo === title,
    );
    assert.ok(created);
    assert.equal(created.estado, "borrador");
    await go(p, "/panel/organizacion/actividad/" + created.id_actividad);
    await operation(p, "POST", "/publicar", () =>
      p.getByRole("button", { name: "Publicar", exact: true }).click(),
    );
    await p.reload();
    await ready(p);
    const after = await read(
      p,
      "/organizacion/actividades/" + created.id_actividad,
    );
    assert.equal(after.estado, "publicada");
    assert.equal(after.titulo, title);
    assert.equal(
      after.imagen_url,
      "https://images.unsplash.com/photo-1441974231531-c6227db76b6e",
    );
    await capture(p, "publicada");
    return {
      invalidDatesBlocked: true,
      draft: 201,
      publish: 200,
      state: "publicada",
      imagePreserved: true,
      reload: true,
    };
  });
  await test("TC122", async () => {
    const p = await session("organizacion");
    await manage(p, "accept");
    assert.equal((await enrollment(p, "accept")).estado, "pendiente");
    assert.equal(
      (await read(p, "/organizacion/actividades/" + f.activities.accept.id))
        .cupos_disponibles,
      5,
    );
    await operation(
      p,
      "POST",
      "/organizacion/inscripciones/" + f.enrollments.accept + "/aceptar",
      () => p.getByRole("button", { name: "Aceptar", exact: true }).click(),
    );
    await p.reload();
    await ready(p);
    await p.getByRole("button", { name: "Inscripciones", exact: true }).click();
    await p.getByText("aceptada", { exact: true }).waitFor();
    assert.equal((await enrollment(p, "accept")).estado, "aceptada");
    assert.equal(
      (await read(p, "/organizacion/actividades/" + f.activities.accept.id))
        .cupos_disponibles,
      4,
    );
    await capture(p, "aceptada");
    return {
      accept: 200,
      state: "aceptada",
      seatsBefore: 5,
      seatsAfter: 4,
      reload: true,
    };
  });
  await test("TC123", async () => {
    const p = await session("organizacion");
    await manage(p, "certificate", "Asistencia");
    await operation(
      p,
      "PUT",
      "/organizacion/inscripciones/" +
        f.enrollments.certificate +
        "/asistencia",
      () => p.getByRole("button", { name: "Asistió", exact: true }).click(),
    );
    assert.equal((await enrollment(p, "certificate")).asistio, true);
    await capture(p, "asistencia");
    await p.getByRole("button", { name: "Información", exact: true }).click();
    await operation(p, "POST", "/finalizar", () =>
      p.getByRole("button", { name: "Finalizar actividad" }).click(),
    );
    await p.getByRole("button", { name: "Certificados", exact: true }).click();
    await operation(
      p,
      "POST",
      "/organizacion/inscripciones/" +
        f.enrollments.certificate +
        "/certificado",
      () => p.getByRole("button", { name: "Emitir certificado" }).click(),
    );
    const cert = await enrollment(p, "certificate");
    assert.ok(cert.codigo_verificacion);
    await p.getByRole("button", { name: "Ver certificado" }).click();
    await p.locator("app-certificate").waitFor();
    await capture(p, "emitido");
    await p.reload();
    await ready(p);
    assert.equal(
      (await enrollment(p, "certificate")).codigo_verificacion,
      cert.codigo_verificacion,
    );
    assert.equal(
      (
        await read(
          p,
          "/organizacion/actividades/" + f.activities.certificate.id,
        )
      ).estado,
      "finalizada",
    );
    await go(p, "/verificar-certificado");
    await p.locator("#code").fill(cert.codigo_verificacion);
    const response = await operation(p, "GET", "/certificados/verificar/", () =>
      p.getByRole("button", { name: "Verificar", exact: true }).click(),
    );
    const publicData = await response.json();
    assert.equal(publicData.titulo, f.activities.certificate.title);
    assert.ok(!("nombre" in publicData) && !("apellidos" in publicData));
    await p.getByRole("heading", { name: "Certificado válido" }).waitFor();
    await capture(p, "verificado");
    return {
      attendance: true,
      finalized: true,
      certificatePersists: true,
      publicVerify: 200,
      publicNamesAbsent: true,
      reload: true,
    };
  });
} finally {
  for (const s of sessions.values()) await s.context.close();
  await browser.close();
  await fs.writeFile(
    path.join(out, "results.json"),
    JSON.stringify(results, null, 2),
  );
  await fs.writeFile(
    path.join(out, "requests.json"),
    JSON.stringify(requests, null, 2),
  );
  console.log(
    JSON.stringify(
      results.map((r) => ({ code: r.code, status: r.status, error: r.error })),
      null,
      2,
    ),
  );
  if (results.some((r) => r.status === "Fallido")) process.exitCode = 1;
}
