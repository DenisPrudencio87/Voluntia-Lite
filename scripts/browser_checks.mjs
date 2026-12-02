import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import { chromium } from '../frontend/node_modules/playwright/index.mjs';
const root = path.resolve(import.meta.dirname, '..');
const f = JSON.parse(await fs.readFile(path.join(root, '.local/phase2-credentials.json'), 'utf8'));
assert.equal(f.base_url, 'http://localhost:8517');
const browser = await chromium.launch({channel:'chrome', headless:true});
const results = [];
async function check(code, objective, task) {
  try { await task(); results.push({code, objective, status:'Aprobado'}); }
  catch(e) { results.push({code, objective, status:'Fallido', error:e.message}); }
}
async function ready(p) { await p.locator('main h1,main h2').first().waitFor(); await p.locator('[role=status]').waitFor({state:'hidden'}); }
async function login(role) {
  const context = await browser.newContext({viewport:{width:360,height:800},locale:'es-PE',timezoneId:'America/Lima'});
  const p = await context.newPage(); await p.goto(f.base_url+'/acceso'); await ready(p);
  await p.locator('#username').fill(f.accounts[role].username); await p.locator('#password').fill(f.accounts[role].password);
  await p.locator('form button').filter({hasText:'Iniciar sesión'}).click(); await p.waitForURL('**/panel/**'); await ready(p); return {context,p};
}
try {
  const c = await browser.newContext({viewport:{width:360,height:800}}); const p = await c.newPage();
  await p.goto(f.base_url+'/'); await ready(p);
  await check('UI01','Navegación por teclado desde el inicio',async()=>{await p.keyboard.press('Tab');assert.equal(await p.locator(':focus').getAttribute('href'),'/');});
  await p.goto(f.base_url+'/registro'); await ready(p);
  await check('UI02','Registro vacío bloqueado con mensaje visible',async()=>{
    let posts=0; const listener=r=>{if(r.method()==='POST')posts++};p.on('request',listener);
    await p.locator('form button[type=submit],form button.btn-primary').last().click();
    await p.locator('.text-danger').first().waitFor(); assert.equal(posts,0);p.off('request',listener);
  });
  await c.close();
  const v=await login('voluntario'); await v.p.getByRole('button',{name:'Mi perfil',exact:true}).click();await v.p.locator('#bio').waitFor();
  await check('UI03','Nombres protegidos durante 60 días y descripción limitada',async()=>{assert.equal(await v.p.locator('#name').getAttribute('readonly'),'');assert.equal(await v.p.locator('#bio').getAttribute('maxlength'),'300');assert.match(await v.p.locator('main').innerText(),/Podrás cambiar tus nombres a partir/);});
  await check('UI04','Cinco habilidades seleccionables; sexta bloqueada',async()=>{
    const boxes=v.p.locator('fieldset input[type=checkbox]');for(const b of await boxes.all())if(await b.isChecked())await b.uncheck();
    for(let i=0;i<5;i++)await boxes.nth(i).check();
    await v.p.waitForFunction(()=>document.querySelectorAll('fieldset input:checked').length===5 && document.querySelectorAll('fieldset input:disabled').length>0);
    assert.equal(await boxes.nth(5).isDisabled(),true);
  });await v.context.close();
  const o=await login('organizacion');await o.p.getByRole('button',{name:'Nueva actividad',exact:true}).click();
  await o.p.locator('#title').fill('Revisión visual de actividad');await o.p.locator('#description').fill('Participación comunitaria para revisar el formulario.');await o.p.locator('#place').fill('Huancayo');
  const start=new Date(Date.now()+10*86400000).toISOString().slice(0,16);const end=new Date(Date.now()+10*86400000+7200000).toISOString().slice(0,16);
  await check('UI05','Fin igual a inicio muestra error inmediato y bloquea guardar',async()=>{
    await o.p.locator('#start').fill(start);await o.p.locator('#end').fill(start);await o.p.locator('#date-error').waitFor();assert.equal(await o.p.getByRole('button',{name:'Guardar borrador'}).isDisabled(),true);
    await o.p.locator('#end').fill(end);assert.equal(await o.p.getByRole('button',{name:'Guardar borrador'}).isEnabled(),true);
  });
  await check('UI06','Imagen insegura bloqueada y fallback de URL HTTPS inaccesible',async()=>{
    const image=o.p.locator('[formcontrolname=imagen_url]');await image.fill('http://localhost/private.png');assert.equal(await o.p.getByRole('button',{name:'Guardar borrador'}).isDisabled(),true);
    await o.p.route('https://images.unsplash.com/phase2-missing-image',r=>r.abort());await image.fill('https://images.unsplash.com/phase2-missing-image');
    const preview=o.p.locator('.image-preview img');await preview.waitFor();await o.p.waitForFunction(()=>{const i=document.querySelector('.image-preview img');return i?.getAttribute('src')?.startsWith('/images/categoria-') && i.complete && i.naturalWidth>0;});
    assert.equal(await preview.evaluate(i=>i.complete&&i.naturalWidth>0),true);assert.equal(await o.p.getByRole('button',{name:'Guardar borrador'}).isEnabled(),true);
  }); await o.context.close();
} finally {
  await browser.close();await fs.writeFile(path.join(root,'.local/browser-checks-phase2.json'),JSON.stringify(results,null,2));console.log(JSON.stringify(results,null,2));
  if(results.some(r=>r.status==='Fallido'))process.exitCode=1;
}
