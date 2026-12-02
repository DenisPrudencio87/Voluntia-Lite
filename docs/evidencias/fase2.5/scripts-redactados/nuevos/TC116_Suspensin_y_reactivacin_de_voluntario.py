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
        await elem.fill('ts_admin')
        elem = page.get_by_role('textbox', name='Contraseña')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('button', name='Iniciar sesión')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Usuarios')
        await elem.click(timeout=10000)
        elem = page.get_by_role('textbox', name='Buscar usuario o nombre')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('a25_suspend_vol')
        elem = page.get_by_role('button', name='Filtrar')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Suspender')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Salir')
        await elem.click(timeout=10000)
        elem = page.get_by_role('link', name='Iniciar sesión')
        await elem.click(timeout=10000)
        elem = page.get_by_role('textbox', name='Nombre de usuario')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('a25_suspend_vol')
        elem = page.get_by_role('textbox', name='Contraseña')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('button', name='Iniciar sesión')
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
        elem = page.get_by_role('textbox', name='Buscar usuario o nombre')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('a25_suspend_vol')
        elem = page.get_by_role('button', name='Filtrar')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Activar')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Salir')
        await elem.click(timeout=10000)
        elem = page.get_by_role('link', name='Iniciar sesión')
        await elem.click(timeout=10000)
        elem = page.get_by_role('textbox', name='Nombre de usuario')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('a25_suspend_vol')
        elem = page.get_by_role('textbox', name='Contraseña')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('button', name='Iniciar sesión')
        await elem.click(timeout=10000)
        (await expect(page).to_have_url(re.compile('/panel/voluntario'), timeout=15000), 'La cuenta reactivada accede al panel de voluntario.')
        await asyncio.sleep(5)
    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()
asyncio.run(run_test())
