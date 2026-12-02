import fs from 'node:fs/promises';
import path from 'node:path';
import { chromium } from '../frontend/node_modules/playwright/index.mjs';

// Solo la instancia funcional y sus cuentas exclusivas. Las capturas son privadas.
const root = path.resolve(import.meta.dirname, '..');
const fixture = JSON.parse(await fs.readFile(path.join(root, '.local/phase2-credentials.json'), 'utf8'));
if (fixture.base_url !== 'http://localhost:8517') throw new Error('Destino funcional no permitido');
const output = path.join(root, '.local', process.argv[2] || 'responsive-phase2');
await fs.mkdir(output, { recursive: true });
const browser = await chromium.launch({ channel: 'chrome', headless: true });
const sizes = [[360, 800], [768, 1024], [1440, 900]];
const results = [];
const errors = [];
async function ready(page) {
  await page.locator('main h1, main h2').first().waitFor();
  await page.locator('[role=status]').waitFor({ state: 'hidden' });
}
async function capture(page, screen) {
  await ready(page);
  for (const [width, height] of sizes) {
    await page.setViewportSize({ width, height });
    await page.evaluate(async () => {
      for (const img of document.images) img.loading = 'eager';
      await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
      await document.fonts.ready;
    });
    const metrics = await page.evaluate(() => ({
      overflow: document.documentElement.scrollWidth > innerWidth + 1,
      documentWidth: document.documentElement.scrollWidth,
      brokenImages: [...document.images].filter(i => !i.complete || !i.naturalWidth).length,
      clippedControls: [...document.querySelectorAll('input,select,textarea,button,a.btn')]
        .filter(e => e.getClientRects().length && !e.closest('.table-responsive'))
        .filter(e => { const r = e.getBoundingClientRect(); return r.left < -1 || r.right > innerWidth + 1; })
        .map(e => e.id || e.textContent.trim().slice(0, 45)),
      scrollTables: [...document.querySelectorAll('.table-responsive')].filter(e => e.scrollWidth > e.clientWidth).length,
    }));
    await page.screenshot({ path: path.join(output, `${screen}-${width}.png`), fullPage: true, animations: 'disabled' });
    results.push({ screen, width, height, ...metrics });
  }
}
async function navigate(page, route) {
  await page.goto(fixture.base_url + route);
  await ready(page);
}
async function context(role) {
  const c = await browser.newContext({ locale: 'es-PE', timezoneId: 'America/Lima' });
  const p = await c.newPage();
  p.on('pageerror', e => errors.push({ type: 'pageerror', message: e.message }));
  p.on('console', message => {
    if (message.type() !== 'error') return;
    // auth/me devuelve 401 al restaurar una visita anónima: resultado esperado.
    if (message.location().url.endsWith('/api/v1/auth/me') && message.text().includes('401')) return;
    errors.push({ type: 'console', message: message.text(), path: message.location().url ? new URL(message.location().url).pathname : '' });
  });
  p.on('response', r => {
    if (r.status() >= 400 && !(r.status() === 401 && r.url().endsWith('/auth/me')))
      errors.push({ type: 'http', status: r.status(), path: new URL(r.url()).pathname });
  });
  if (role) {
    await navigate(p, '/acceso');
    await p.locator('#username').fill(fixture.accounts[role].username);
    await p.locator('#password').fill(fixture.accounts[role].password);
    await p.locator('form button').filter({ hasText: 'Iniciar sesión' }).click();
    await p.waitForURL('**/panel/**');
    await ready(p);
  }
  return { c, p };
}
try {
  const { c, p } = await context();
  for (const [name, route] of [['inicio','/'],['catalogo','/actividades'],['detalle','/actividades/'+fixture.activities.enroll],['acceso','/acceso'],['registro-voluntario','/registro']]) {
    await navigate(p, route); await capture(p, name);
  }
  await p.getByRole('button', { name: 'Represento una organización' }).click();
  await capture(p, 'registro-organizacion');
  await navigate(p, '/verificar-certificado');
  await p.locator('#code').fill(fixture.certificate.code);
  await p.getByRole('button', { name: 'Verificar', exact: true }).click();
  await p.getByRole('heading', { name: 'Certificado válido' }).waitFor();
  await capture(p, 'verificacion');
  await c.close();
  const v = await context('voluntario');
  await capture(v.p, 'panel-voluntario');
  await v.p.getByRole('button', { name: 'Mi perfil', exact: true }).click();
  await v.p.locator('#bio').waitFor(); await capture(v.p, 'perfil');
  await v.p.getByRole('button', { name: 'Mis certificados', exact: true }).click();
  await v.p.locator('app-certificate').first().waitFor(); await capture(v.p, 'certificado');
  await v.c.close();
  const o = await context('organizacion');
  await capture(o.p, 'panel-organizacion');
  await o.p.getByRole('button', { name: 'Nueva actividad', exact: true }).click();
  await o.p.locator('#title').waitFor(); await capture(o.p, 'nueva-actividad');
  await navigate(o.p, '/panel/organizacion/actividad/'+fixture.activities.applicant);
  await o.p.getByRole('button', { name: 'Inscripciones', exact: true }).click();
  await capture(o.p, 'inscripciones');
  await o.p.getByRole('button', { name: 'Ver postulante', exact: true }).click();
  await o.p.locator('app-applicant-card h3').first().waitFor();
  await capture(o.p, 'postulante');
  await o.c.close();
  const a = await context('administrador');
  await capture(a.p, 'administracion'); await a.c.close();
} finally {
  await browser.close();
  await fs.writeFile(path.join(output, 'results.json'), JSON.stringify({ results, errors }, null, 2));
  console.log(JSON.stringify({ captures: results.length, overflow: results.filter(r => r.overflow), brokenImages: results.filter(r => r.brokenImages), clippedControls: results.filter(r => r.clippedControls.length), errors }, null, 2));
  if (results.some(r => r.overflow || r.brokenImages || r.clippedControls.length) || errors.length) process.exitCode = 1;
}
