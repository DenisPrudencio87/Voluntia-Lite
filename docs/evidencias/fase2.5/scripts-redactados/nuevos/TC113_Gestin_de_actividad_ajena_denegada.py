# Copia redactada de código generado; sin credenciales de ejecución.
import asyncio
import re
from playwright import async_api
from playwright.async_api import expect

async def run_test():
    pw = None
    browser = None
    context = None
    try:
        pw = await async_api.async_playwright().start()
        browser = await pw.chromium.launch(headless=True, args=['--window-size=1280,720', '--disable-dev-shm-usage', '--ipc=host', '--single-process'])
        context = await browser.new_context()
        context.set_default_timeout(15000)
        page = await context.new_page()
        await page.goto('http://localhost:8517')
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=5000)
        except Exception:
            pass
        elem = page.get_by_role('link', name='Iniciar sesión')
        await elem.click(timeout=10000)
        elem = page.get_by_role('textbox', name='Nombre de usuario')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('ts_organizacion')
        elem = page.get_by_role('textbox', name='Contraseña')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('button', name='Iniciar sesión')
        await elem.click(timeout=10000)
        await page.goto('http://localhost:8517/api/v1/auth/me')
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=5000)
        except Exception:
            pass
        await page.go_back()
        elem = page.get_by_role('row', name='Fase2 Voluntia 02-12-2026').get_by_role('link')
        await elem.click(timeout=10000)
        await page.goto('http://localhost:8517/panel/organizacion/actividad/19')
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=5000)
        except Exception:
            pass
        elem = page.get_by_role('link', name='API / Swagger')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='get /api/v1/organizacion/actividades/{id}', exact=True)
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Try it out')
        await elem.click(timeout=10000)
        elem = page.get_by_role('textbox', name='id')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('button', name='Execute')
        await elem.click(timeout=10000)
        await page.mouse.wheel(0, 300)
        elem = page.get_by_role('button', name='put /api/v1/organizacion/actividades/{id}', exact=True)
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Try it out')
        await elem.click(timeout=10000)
        await page.mouse.wheel(0, 300)
        (await expect(page.locator('[id="operations-Organización-org_detail_api_v1_organizacion_actividades__id__get"]').nth(0)).to_contain_text('404', timeout=15000), 'Expected the GET response for the foreign activity to show 404.')
        raise AssertionError('Test blocked during agent run: ' + 'TEST BLOCKED La comprobación quedó incompleta: la ruta gestora de la actividad ajena mostró «Actividad no encontrada» y la consulta GET en Swagger devolvió 404. No se envió el PUT porque solo estaba disponible un cuerpo de ejemplo y no se contaba con los datos originales del propietario para verificar o proteger su estado. Tampoco se pudo confirmar desde la cuenta propietaria que el título, las...' + ' — the exported script cannot reproduce a PASS in this environment.')
        await asyncio.sleep(5)
    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()
asyncio.run(run_test())
