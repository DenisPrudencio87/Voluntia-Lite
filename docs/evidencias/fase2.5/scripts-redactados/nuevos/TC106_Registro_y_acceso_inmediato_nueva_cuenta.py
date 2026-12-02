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
        elem = page.get_by_role('link', name='Crear cuenta')
        await elem.click(timeout=10000)
        elem = page.get_by_role('textbox', name='Nombres')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('textbox', name='Apellidos')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('textbox', name='Nombre de usuario')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('a25_register_f5a5e2')
        elem = page.get_by_role('textbox', name='Contraseña', exact=True)
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('textbox', name='Confirmar contraseña')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('textbox', name='DNI')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('[VALOR OMITIDO]')
        elem = page.get_by_role('checkbox', name='He leído y acepto el aviso de')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Crear cuenta')
        await elem.click(timeout=10000)
        elem = page.get_by_role('textbox', name='Nombre de usuario')
        await elem.wait_for(state='visible', timeout=10000)
        await elem.fill('a25_register_f5a5e2')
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
        (await expect(page).to_have_url(re.compile('/panel/voluntario'), timeout=15000), 'Expected the volunteer panel to remain available after reloading.')
        raise AssertionError('Test blocked during agent run: ' + 'TEST BLOCKED El flujo de registro e inicio de sesión y la persistencia del panel se verificaron en la interfaz. No fue posible comprobar que el registro devolviera HTTP 202 ni que el inicio de sesión devolviera HTTP 200, porque esos códigos no se mostraron; por tanto, la verificación completa de la prueba queda pendiente. Observations: - El registro se envió mediante la interfaz y esta mostró u...' + ' — the exported script cannot reproduce a PASS in this environment.')
        await asyncio.sleep(5)
    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()
asyncio.run(run_test())
