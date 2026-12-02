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
        elem = page.get_by_role('link', name='API / Swagger')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='get /api/v1/auth/me', exact=True)
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Try it out')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Execute')
        await elem.click(timeout=10000)
        await page.go_back()
        await page.go_back()
        await page.goto('http://localhost:8517/')
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=5000)
        except Exception:
            pass
        elem = page.get_by_role('link', name='Mi panel')
        await elem.click(timeout=10000)
        elem = page.get_by_role('link', name='API / Swagger')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='get /api/v1/admin/estadisticas', exact=True)
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Try it out')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Execute')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='get /api/v1/admin/usuarios', exact=True)
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Try it out')
        await elem.click(timeout=10000)
        elem = page.locator('#operations-Administrador-users_api_v1_admin_usuarios_get').get_by_role('button', name='Execute')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='get /api/v1/admin/organizaciones', exact=True)
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Try it out')
        await elem.click(timeout=10000)
        elem = page.locator('#operations-Administrador-organizations_api_v1_admin_organizaciones_get').get_by_role('button', name='Execute')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='get /api/v1/admin/actividades', exact=True)
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Try it out')
        await elem.click(timeout=10000)
        elem = page.locator('#operations-Administrador-all_activities_api_v1_admin_actividades_get').get_by_role('button', name='Execute')
        await elem.click(timeout=10000)
        await page.goto('http://localhost:8517/')
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=5000)
        except Exception:
            pass
        elem = page.get_by_role('link', name='Mi panel')
        await elem.click(timeout=10000)
        elem = page.get_by_role('link', name='API / Swagger')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='get /api/v1/admin/estadisticas', exact=True)
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Try it out')
        await elem.click(timeout=10000)
        elem = page.get_by_role('button', name='Execute')
        await elem.click(timeout=10000)
        (await expect(page.get_by_role('table').nth(0)).to_contain_text('"organizaciones" : 18', timeout=15000), 'Expected Admin Stats to report the same organization total as the complete list.')
        await asyncio.sleep(5)
    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()
asyncio.run(run_test())
