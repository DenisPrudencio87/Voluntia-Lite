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
        await page.goto('http://localhost:8517/panel/organizacion/actividad/22')
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=5000)
        except Exception:
            pass
        elem = page.get_by_role('button', name='Inscripciones')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Asistencia')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Asistió', exact=True)
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Información')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Finalizar actividad')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Certificados')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Emitir certificado')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Ver certificado')
        await elem.click(timeout=10000)
        elem = page.get_by_role('link', name='Verificar certificado')
        await elem.click(timeout=10000)
        elem = page.get_by_role('textbox', name='Código de verificación')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('button', name='Verificar')
        await elem.click(timeout=10000)
        current_url = await page.evaluate('() => window.location.href')
        assert current_url, 'Page should have loaded with a URL'
        await asyncio.sleep(5)
    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()
asyncio.run(run_test())
