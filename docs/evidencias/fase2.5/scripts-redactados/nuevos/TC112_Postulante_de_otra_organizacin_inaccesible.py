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
        await page.goto('http://localhost:8517/api/v1/organizacion/inscripciones/15/postulante')
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=5000)
        except Exception:
            pass
        await page.goto('http://localhost:8517/api/v1/organizacion/inscripciones/15/postulante/dni')
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=5000)
        except Exception:
            pass
        (await expect(page.locator('xpath=/html/body/app-root/main/ng-component/section/form/input').nth(0)).to_contain_text('404', timeout=15000), 'Expected the GET response to visibly confirm the expected 404 status.')
        raise AssertionError('Test blocked during agent run: ' + 'TEST BLOCKED No se pudo confirmar el resultado completo: las respuestas visibles no muestran el código HTTP y no hay evidencia visible para comprobar que la actividad y la inscripción ajenas permanecen sin cambios. Observations: - El GET de postulante mostró `Actividad no encontrada`. - El GET de DNI mostró `Actividad no encontrada` y no expuso datos personales. - No se mostró el código HTTP ni...' + ' — the exported script cannot reproduce a PASS in this environment.')
        await asyncio.sleep(5)
    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()
asyncio.run(run_test())
