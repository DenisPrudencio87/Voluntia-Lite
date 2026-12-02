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
        await elem.fill('ts_voluntario')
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
        elem = page.get_by_role('link', name='Actividades', exact=True)
        await elem.click(timeout=10000)
        elem = page.get_by_role('article').filter(has_text='Iniciativa del ValleAuditoria25 duplicate04/12/2026 20:56 · LimaHuancayo5').get_by_role('link')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Inscribirme')
        await elem.click(timeout=10000)
        elem = page.get_by_role('link', name='Mi panel')
        await elem.click(timeout=10000)
        (await expect(page.locator('tbody').nth(0)).to_contain_text('Auditoria25 duplicate', timeout=15000), 'Expected the enrollment row to show «Auditoria25 duplicate».')
        (await expect(page.locator('xpath=/html/body/app-root/main/ng-component/section/div/table/tbody/tr[13]/td[4]').nth(0)).to_have_text('pendiente', timeout=15000), 'Expected the enrollment status to remain «pendiente».')
        raise AssertionError('Test blocked during agent run: ' + 'TEST BLOCKED La interfaz confirmó que ya existía una inscripción y, al volver al panel, “Auditoria25 duplicate” seguía en estado “pendiente” y aparecía una vez. No se pudo completar la verificación exacta solicitada: la página no muestra el código HTTP ni el ID de la inscripción para comparar con el original. Observations: - El intento de inscripción mostró un mensaje de registro existente; el ...' + ' — the exported script cannot reproduce a PASS in this environment.')
        await asyncio.sleep(5)
    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()
asyncio.run(run_test())
