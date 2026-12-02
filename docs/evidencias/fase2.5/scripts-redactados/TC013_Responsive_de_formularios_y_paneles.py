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
        elem = page.get_by_role('button', name='Soy voluntario')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Represento una organización')
        await elem.click(timeout=10000)
        elem = page.get_by_label('Navegación principal').get_by_role('link', name='Iniciar sesión')
        await elem.click(timeout=10000)
        elem = page.get_by_role('textbox', name='Nombre de usuario')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('ts_admin')
        elem = page.get_by_role('textbox', name='Contraseña')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('button', name='Iniciar sesión')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Usuarios')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Organizaciones')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Actividades')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Salir')
        await elem.click(timeout=10000)
        await page.get_by_role('link', name='Explorar actividades').nth(0).scroll_into_view_if_needed()
        (await expect(page.get_by_role('link', name='Explorar actividades').nth(0)).to_be_visible(timeout=15000), 'Expected the “Explorar actividades” control to remain visible and usable at all three requested viewport sizes.')
        raise AssertionError('Test blocked during agent run: ' + 'TEST BLOCKED The requested responsive checks could not be completed because the browser viewport is fixed at 1280×720. Behavior at 360×800, 768×1024, and 1440×900—including horizontal overflow, image adaptation, and button usability—remains unverified. Observations: - The home page is visible at the fixed viewport. - Prior steps reviewed both registration roles, the access page, and administrat...' + ' — the exported script cannot reproduce a PASS in this environment.')
        await asyncio.sleep(5)
    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()
asyncio.run(run_test())
