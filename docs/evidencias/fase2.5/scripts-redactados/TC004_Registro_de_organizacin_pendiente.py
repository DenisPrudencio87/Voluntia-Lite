# Copia redactada para auditoría; no ejecutable con datos omitidos.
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
        elem = page.get_by_role('link', name='Crear cuenta')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Represento una organización')
        await elem.click(timeout=10000)
        elem = page.get_by_role('textbox', name='Nombres del responsable')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('textbox', name='Apellidos')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('textbox', name='Nombre de usuario')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('textbox', name='Contraseña', exact=True)
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('textbox', name='Confirmar contraseña')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('textbox', name='Nombre de organización')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('textbox', name='Descripción de la organización')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        await page.mouse.wheel(0, 300)
        elem = page.get_by_role('button', name='Solicitar registro de')
        await elem.click(timeout=10000)
        elem = page.get_by_role('textbox', name='Nombre de usuario')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('textbox', name='Contraseña')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('button', name='Iniciar sesión')
        await elem.click(timeout=10000)
        (await expect(page.locator('td').nth(0)).to_have_text('Aún no has creado actividades.', timeout=15000), 'La lista de actividades muestra su estado vacío.')
        await asyncio.sleep(5)
    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()
asyncio.run(run_test())
